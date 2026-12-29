"""Render verification reports independently of the Qt view model."""

from collections.abc import Callable, Sequence
from datetime import datetime

from hash_turbo.core.models import VerifyResult, VerifyStatus


def format_verify_report(
    results: Sequence[VerifyResult],
    *,
    timestamp: datetime,
    hash_file_label: str,
    total: int,
    passed: int,
    failed: int,
    missing: int,
    new_files: Sequence[str],
    scan_errors: Sequence[str] = (),
    scan_limit_note: str = "",
    translate: Callable[[str], str],
) -> str:
    """Return the localized report without reading the clock or touching disk."""
    _ = translate
    lines = [
        _("hash-turbo verification report"),
        _("Date: {}").format(timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")),
        _("Hash file: {}").format(hash_file_label),
        "",
        _("Total: {}  Passed: {}  Failed: {}  Missing: {}  New: {}").format(
            total, passed, failed, missing, len(new_files),
        ),
    ]
    if scan_limit_note:
        lines.append(scan_limit_note)
    lines.append("")

    for result in results:
        if result.status is VerifyStatus.OK:
            lines.append(f"  OK      {result.entry.path}")
        elif result.status is VerifyStatus.FAILED:
            lines.append(f"  FAILED  {result.entry.path}")
            lines.append(f"          expected: {result.entry.expected_hash}")
        else:
            lines.append(f"  MISSING {result.entry.path}")

    if new_files:
        lines.extend(("", _("New files (no hash entry):")))
        lines.extend(f"  NEW     {path}" for path in new_files)

    if scan_errors:
        lines.extend(("", _("New-file scan incomplete, could not read:")))
        lines.extend(f"  ERROR   {error}" for error in scan_errors)

    return "\n".join(lines) + "\n"
