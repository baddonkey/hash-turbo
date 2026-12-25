"""Tests for locating files listed in a hash file."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from hash_turbo.infra.entry_path import resolve_entry_path


@pytest.mark.parametrize("entry", ["sub/a.txt", "sub\\a.txt"])
def test_resolve_entry_path_either_separator_finds_file(tmp_path: Path, entry: str) -> None:
    (tmp_path / "sub").mkdir()
    target = tmp_path / "sub" / "a.txt"
    target.write_text("a", encoding="utf-8")

    assert resolve_entry_path(tmp_path, entry) == target


@pytest.mark.skipif(os.sep == "\\", reason="backslash cannot be part of a Windows file name")
def test_resolve_entry_path_literal_backslash_name_wins(tmp_path: Path) -> None:
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "a.txt").write_text("a", encoding="utf-8")
    literal = tmp_path / "sub\\a.txt"
    literal.write_text("literal", encoding="utf-8")

    assert resolve_entry_path(tmp_path, "sub\\a.txt") == literal


def test_resolve_entry_path_missing_file_returns_literal(tmp_path: Path) -> None:
    assert resolve_entry_path(tmp_path, "no\\file") == tmp_path / "no\\file"
