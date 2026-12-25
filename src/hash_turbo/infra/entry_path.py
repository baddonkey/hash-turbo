"""Locate the file a hash file entry refers to."""

from __future__ import annotations

import os
from pathlib import Path


def resolve_entry_path(base_dir: Path, entry_path: str) -> Path:
    """Return the path of *entry_path* relative to *base_dir*.

    Windows accepts both separators.  Elsewhere a backslash is a valid file
    name character, so an entry is taken literally first and only read as a
    Windows-style path when that finds a file the literal path does not.
    """
    literal = base_dir / entry_path
    if os.sep == "\\" or "\\" not in entry_path or literal.exists():
        return literal
    converted = base_dir / entry_path.replace("\\", "/")
    return converted if converted.exists() else literal


__all__ = ["resolve_entry_path"]
