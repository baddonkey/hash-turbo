"""Tests for the CLI ``--separator`` option of ``hash``."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from hash_turbo.cli.app import main


@pytest.fixture
def manifest(tmp_path: Path) -> Path:
    (tmp_path / "data" / "sub").mkdir(parents=True)
    (tmp_path / "data" / "sub" / "a.txt").write_text("a", encoding="utf-8")
    return tmp_path / "data.sha256"


def _hash(manifest: Path, *options: str) -> str:
    result = CliRunner().invoke(
        main, ["hash", str(manifest.parent / "data"), "-r", "-o", str(manifest), *options],
    )
    assert result.exit_code == 0, result.output
    return manifest.read_text(encoding="utf-8")


def test_hash_default_writes_posix_paths(manifest: Path) -> None:
    assert _hash(manifest).endswith("*data/sub/a.txt\n")


def test_hash_windows_separator_verifies_on_every_platform(manifest: Path) -> None:
    assert _hash(manifest, "--separator", "windows").endswith("*data\\sub\\a.txt\n")

    result = CliRunner().invoke(main, ["verify", str(manifest), "--strict"])

    assert result.exit_code == 0, result.output
    assert "data\\sub\\a.txt: OK" in result.output
