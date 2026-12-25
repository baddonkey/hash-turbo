"""Tests for converting paths between separator styles."""

from __future__ import annotations

import pytest

from hash_turbo.core.sanitizer import PathSeparator


@pytest.mark.parametrize(
    ("separator", "expected"),
    [
        (PathSeparator.POSIX, "a/b/c"),
        (PathSeparator.WINDOWS, "a\\b\\c"),
        (PathSeparator.KEEP, "a\\b/c"),
    ],
)
def test_apply_mixed_separators_uses_requested_style(
    separator: PathSeparator, expected: str,
) -> None:
    assert separator.apply("a\\b/c") == expected


def test_from_native_windows_path_becomes_posix() -> None:
    assert PathSeparator.POSIX.from_native("a\\b", native="\\") == "a/b"


def test_from_native_posix_path_becomes_windows() -> None:
    assert PathSeparator.WINDOWS.from_native("a/b", native="/") == "a\\b"


def test_from_native_backslash_in_posix_file_name_is_kept() -> None:
    assert PathSeparator.POSIX.from_native("dir/a\\b", native="/") == "dir/a\\b"
