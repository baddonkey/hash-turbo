"""Invented sample files for documentation screenshots and videos.

Recordings must never use or show local files of the machine they are made
on.  Everything visible comes from here: made-up photos in a neutral folder
that is created for the recording and removed afterwards.
"""

from __future__ import annotations

import hashlib
import shutil
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

DEMO_ROOT = Path("C:/demo") if sys.platform == "win32" else Path("/tmp/demo")

_PHOTOS = (
    "beach.jpg",
    "forest.jpg",
    "harbour.jpg",
    "lake.jpg",
    "mountains.jpg",
    "sunset.jpg",
    "city/bridge.jpg",
    "city/market.jpg",
)


def _content(name: str) -> bytes:
    return f"hash-turbo demo file: {name}\n".encode()


@contextmanager
def demo_photos() -> Iterator[Path]:
    """Create the invented ``photos`` folder, yield it, then remove it."""
    try:
        DEMO_ROOT.mkdir()
    except FileExistsError:
        sys.exit(f"ERROR: {DEMO_ROOT} already exists. Check its contents and remove it first.")
    try:
        photos = DEMO_ROOT / "photos"
        for name in _PHOTOS:
            path = photos / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(_content(name))
        yield photos
    finally:
        shutil.rmtree(DEMO_ROOT, ignore_errors=True)


def gnu_hash_file_text() -> str:
    """Return an unsorted GNU hash file for the invented photos."""
    return "".join(
        f"{hashlib.sha256(_content(name)).hexdigest()} *photos/{name}\n"
        for name in reversed(_PHOTOS)
    )
