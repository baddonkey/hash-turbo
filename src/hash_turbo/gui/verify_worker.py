"""Background worker thread for hash verification."""

from __future__ import annotations

import logging
import os
import threading
from collections import deque
from pathlib import Path
from typing import Sequence

from PySide6.QtCore import QObject, QThread, Signal

from hash_turbo.core.exclude_filter import ExcludeFilter
from hash_turbo.core.hasher import Hasher
from hash_turbo.core.models import HashEntry, VerifyResult, VerifyStatus
from hash_turbo.core.verifier import Verifier
from hash_turbo.infra.hash_retry import DriveProbe, RetryPolicy, hash_with_retry
from hash_turbo.infra.work_pool import WorkPool

_log = logging.getLogger(__name__)


class VerifyWorker(QThread):
    """Background worker that hashes files referenced by hash entries."""

    work_finished = Signal()
    work_error = Signal(str)

    def __init__(
        self,
        entries: Sequence[HashEntry],
        base_dir: Path,
        *,
        detect_new: bool = False,
        binary_only: bool = True,
        exclude_filter: ExcludeFilter | None = None,
        exclude_paths: Sequence[Path] | None = None,
        new_files_subdir: str | None = None,
        retry_policy: RetryPolicy | None = None,
        drive_probe: DriveProbe | None = None,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._entries = list(entries)
        self._base_dir = base_dir
        self._detect_new = detect_new
        self._binary_only = binary_only
        self._exclude_filter = exclude_filter
        self._exclude_paths: set[str] = set()
        if exclude_paths:
            for ep in exclude_paths:
                self._exclude_paths.add(os.path.realpath(ep).casefold())
        self._new_files_subdir = new_files_subdir
        self._cancel_event = threading.Event()
        self._retry_policy = retry_policy or RetryPolicy()
        self._drive_probe = drive_probe
        self._pool: WorkPool[HashEntry, VerifyResult] | None = None
        self._result_queue: deque[tuple[int, VerifyResult]] = deque()

        self.total_count = len(self._entries)
        self.is_scanning_new = False
        self.new_files: list[str] = []
        self.scan_errors: list[str] = []

    @property
    def completed_count(self) -> int:
        return self._pool.completed if self._pool is not None else 0

    def drain_results(self, max_items: int = 20) -> list[tuple[int, VerifyResult]]:
        batch: list[tuple[int, VerifyResult]] = []
        for _ in range(max_items):
            try:
                batch.append(self._result_queue.popleft())
            except IndexError:
                break
        return batch

    def run(self) -> None:
        try:
            _log.info(
                "Verify started: %d entries, base_dir=%s, detect_new=%s",
                self.total_count, self._base_dir, self._detect_new,
            )
            self._hash_entries()
            if self._detect_new and not self._cancel_event.is_set():
                self.is_scanning_new = True
                self._scan_new_files()
                self.is_scanning_new = False
            if not self._cancel_event.is_set():
                _log.info(
                    "Verify finished: %d/%d completed",
                    self.completed_count, self.total_count,
                )
                self.work_finished.emit()
            else:
                _log.info("Verify cancelled at %d/%d",
                          self.completed_count, self.total_count)
        except Exception as e:
            _log.exception("Verify error")
            self.work_error.emit(str(e))

    def _hash_entries(self) -> None:
        hasher = Hasher()
        workers = max(1, (os.cpu_count() or 2) - 1)
        base_resolved = self._base_dir.resolve()

        def _verify_one(entry: HashEntry) -> VerifyResult:
            file_path = self._base_dir / entry.path
            try:
                resolved = file_path.resolve()
            except OSError:
                return VerifyResult(entry=entry, status=VerifyStatus.MISSING)
            if not resolved.is_relative_to(base_resolved):
                _log.warning("Path traversal blocked: %s", entry.path)
                return VerifyResult(entry=entry, status=VerifyStatus.MISSING)
            binary_mode = True if self._binary_only else entry.binary_mode
            result = hash_with_retry(
                hasher, entry, file_path, self._base_dir, self._cancel_event,
                binary_mode=binary_mode, policy=self._retry_policy,
                probe=self._drive_probe,
            )
            if result is None:
                return VerifyResult(entry=entry, status=VerifyStatus.MISSING)
            return Verifier.verify_entry(entry, result)

        # WorkPool's submission index == manifest index because we submit
        # entries in their original order.
        def _on_result(idx: int, vr: VerifyResult) -> None:
            self._result_queue.append((idx, vr))

        self._pool = WorkPool[HashEntry, VerifyResult](
            _verify_one,
            max_workers=workers,
            cancel_event=self._cancel_event,
            on_result=_on_result,
        )
        self._pool.start()

        try:
            for entry in self._entries:
                if self._cancel_event.is_set():
                    break
                self._pool.submit(entry)
            self._pool.wait_until_done(self.total_count)
        finally:
            cancelled = self._cancel_event.is_set()
            self._pool.shutdown(wait=not cancelled)

    def _scan_new_files(self) -> None:
        """Find files anywhere under the base directory that have no hash entry.

        The scan is limited to ``new_files_subdir`` when that was given.

        Entries are tracked under both their manifest path and their
        symlink-resolved path, matching how verification resolves them, so
        a file verified via ``alias/x`` is not reported as new under
        ``real/x``.  Directories that cannot be read are recorded in
        :attr:`scan_errors` so callers can flag the scan as incomplete.
        """
        base_abs = Path(os.path.abspath(self._base_dir))
        base_real = Path(os.path.realpath(self._base_dir))

        tracked_normalized: set[str] = set()
        for entry in self._entries:
            entry_path = Path(entry.path)
            if entry_path.is_absolute():
                abs_path = Path(os.path.abspath(entry_path))
            else:
                abs_path = Path(os.path.abspath(self._base_dir / entry_path))
            try:
                rel = abs_path.relative_to(base_abs)
            except ValueError:
                rel = entry_path
            tracked_normalized.add(str(rel).replace("\\", "/").casefold())
            try:
                real_rel = Path(os.path.realpath(abs_path)).relative_to(base_real)
            except (OSError, ValueError):
                continue
            tracked_normalized.add(str(real_rel).replace("\\", "/").casefold())

        found: list[str] = []
        errors: list[str] = []
        if not base_real.is_dir():
            self.new_files = found
            self.scan_errors = errors
            return

        def _on_walk_error(err: OSError) -> None:
            path = err.filename or str(base_real)
            try:
                label = str(Path(path).relative_to(base_real))
            except ValueError:
                label = str(path)
            _log.warning("New-file scan could not read %s: %s", path, err.strerror)
            errors.append(f"{label}: {err.strerror or err}")

        scan_root = base_real / self._new_files_subdir if self._new_files_subdir else base_real
        for dirpath, dirnames, filenames in os.walk(scan_root, onerror=_on_walk_error):
            if self._cancel_event.is_set():
                break
            dirnames.sort()
            for name in filenames:
                if self._cancel_event.is_set():
                    break
                child = Path(dirpath, name)
                if not child.is_file():
                    continue
                if self._exclude_filter and self._exclude_filter.is_excluded(name):
                    continue
                if str(child).casefold() in self._exclude_paths:
                    continue
                rel = child.relative_to(base_real)
                if str(rel).replace("\\", "/").casefold() not in tracked_normalized:
                    found.append(str(rel))

        found.sort()
        self.new_files = found
        self.scan_errors = errors

    def request_cancel(self) -> None:
        self._cancel_event.set()


__all__ = ["VerifyWorker"]
