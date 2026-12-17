"""Retry file hashing and wait for a disconnected drive to recover."""

from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from hash_turbo.core.hasher import Hasher
from hash_turbo.core.models import HashEntry, HashResult
from hash_turbo.infra.hash_io import hash_file

_log = logging.getLogger(__name__)


class DriveProbe(Protocol):
    """Probe whether a base directory is reachable."""

    def is_reachable(self, base_dir: Path) -> bool: ...


class _DefaultDriveProbe:
    def is_reachable(self, base_dir: Path) -> bool:
        try:
            return base_dir.exists()
        except OSError:
            return False


@dataclass(frozen=True)
class RetryPolicy:
    """Exponential-backoff retry settings for the verifier."""

    max_retries: int = 3
    initial_delay: float = 1.0
    drive_recovery_timeout: float = 30.0
    drive_poll_interval: float = 2.0

    def delay_for(self, attempt: int) -> float:
        return float(self.initial_delay * (2 ** attempt))


def _wait_for_drive(
    base_dir: Path,
    cancel_event: threading.Event,
    policy: RetryPolicy,
    probe: DriveProbe,
) -> bool:
    """Return True when the drive is reachable again, False on timeout/cancel.

    Sleeps via :meth:`threading.Event.wait` so cancellation interrupts
    the wait immediately instead of after one full poll interval.
    """
    deadline = time.monotonic() + policy.drive_recovery_timeout
    _log.warning("Drive unreachable, waiting for reconnection: %s", base_dir)
    while time.monotonic() < deadline:
        if cancel_event.wait(policy.drive_poll_interval):
            return False
        if probe.is_reachable(base_dir):
            _log.info("Drive reconnected: %s", base_dir)
            return True
    _log.warning(
        "Drive recovery timed out after %.0fs: %s",
        policy.drive_recovery_timeout, base_dir,
    )
    return False


def hash_with_retry(
    hasher: Hasher,
    entry: HashEntry,
    file_path: Path,
    base_dir: Path,
    cancel_event: threading.Event,
    *,
    binary_mode: bool = True,
    policy: RetryPolicy | None = None,
    probe: DriveProbe | None = None,
) -> HashResult | None:
    """Hash a single file with retry + drive recovery; return ``None`` if missing."""
    pol = policy or RetryPolicy()
    drv = probe or _DefaultDriveProbe()
    last_err: Exception | None = None

    for attempt in range(pol.max_retries + 1):
        if cancel_event.is_set():
            return None
        try:
            if not file_path.is_file():
                if not drv.is_reachable(base_dir):
                    if _wait_for_drive(base_dir, cancel_event, pol, drv):
                        if file_path.is_file():
                            return hash_file(
                                hasher, file_path, entry.algorithm,
                                binary_mode=binary_mode,
                            )
                    return None
                if attempt < pol.max_retries:
                    if cancel_event.wait(pol.delay_for(attempt)):
                        return None
                    continue
                return None

            return hash_file(hasher, file_path, entry.algorithm,
                             binary_mode=binary_mode)
        except OSError as exc:
            last_err = exc
            if not drv.is_reachable(base_dir):
                if _wait_for_drive(base_dir, cancel_event, pol, drv):
                    try:
                        return hash_file(
                            hasher, file_path, entry.algorithm,
                            binary_mode=binary_mode,
                        )
                    except OSError:
                        pass
                _log.warning("I/O error (drive unreachable): %s", file_path,
                             exc_info=True)
                return None
            if attempt < pol.max_retries:
                if cancel_event.wait(pol.delay_for(attempt)):
                    return None
                continue
            _log.warning("I/O error after %d attempts: %s", attempt + 1,
                         file_path, exc_info=True)
            return None

    _log.warning("Exhausted retries for %s (last error: %s)", file_path, last_err)
    return None


__all__ = ["DriveProbe", "RetryPolicy", "hash_with_retry"]
