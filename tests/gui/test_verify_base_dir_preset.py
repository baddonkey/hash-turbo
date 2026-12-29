"""Loading a hash file presets the base dir; verifying only uses the fields."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from PySide6.QtCore import QMetaObject, QObject, QUrl
from pytestqt.qtbot import QtBot

_DIGEST = "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"  # "a"


@pytest.fixture
def photos(tmp_path: Path) -> Path:
    folder = tmp_path / "photos"
    folder.mkdir()
    (folder / "a.txt").write_text("a", encoding="utf-8")
    (tmp_path / "unrelated.txt").write_text("x", encoding="utf-8")
    return folder


def _child(app: dict[str, Any], name: str) -> QObject:
    child = app["window"].findChild(QObject, name)
    assert child is not None, name
    return child


def _load(qtbot: QtBot, app: dict[str, Any], path: Path) -> None:
    with qtbot.waitSignal(app["verify_model"].fileLoaded, timeout=5000):
        app["verify_model"].loadFile(QUrl.fromLocalFile(str(path)).toString())


def _preset(app: dict[str, Any]) -> tuple[str, bool]:
    return (
        _child(app, "verifyBaseDirField").property("text"),
        _child(app, "customBaseCheck").property("checked"),
    )


def _click_verify(qtbot: QtBot, app: dict[str, Any]) -> None:
    QMetaObject.invokeMethod(_child(app, "verifyBtn"), "click")
    model = app["verify_model"]
    qtbot.waitUntil(lambda: bool(model.report_path) and not model.isVerifying, timeout=10_000)


def _manifest(path: Path, *entries: str) -> Path:
    path.write_text("".join(f"{_DIGEST} *{e}\n" for e in entries), encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("folder_name", "hash_name"),
    [
        ("photos", "photos.sha256"),
        ("photos", "photos.sanitized.sha256"),
        ("v1.0", "v1.0.sha256"),
        ("v1.0", "v1.0.sanitized.sha256"),
    ],
)
def test_sibling_folder_is_preset_and_verified(
    qtbot: QtBot, qml_app: dict[str, Any], photos: Path, folder_name: str, hash_name: str,
) -> None:
    photos = photos.rename(photos.parent / folder_name)
    _load(qtbot, qml_app, _manifest(photos.parent / hash_name, "a.txt"))
    assert _preset(qml_app) == (str(photos), True)

    _click_verify(qtbot, qml_app)

    assert qml_app["verify_model"].passed_count == 1
    assert "New: 0" in qml_app["verify_model"].logText


def test_entries_relative_to_hash_file_keep_its_folder(
    qtbot: QtBot, qml_app: dict[str, Any], photos: Path,
) -> None:
    _load(qtbot, qml_app, _manifest(photos.parent / "photos.sha256", "photos/a.txt"))
    assert _preset(qml_app) == (str(photos.parent), False)

    _click_verify(qtbot, qml_app)

    # No hidden limit: the whole base dir shown in the field is scanned.
    assert qml_app["verify_model"].passed_count == 1
    assert "unrelated.txt" in qml_app["verify_model"].resultText


def test_hash_file_without_sibling_folder_keeps_its_folder(
    qtbot: QtBot, qml_app: dict[str, Any], photos: Path,
) -> None:
    _load(qtbot, qml_app, _manifest(photos / "checksums.sha256", "a.txt"))
    assert _preset(qml_app) == (str(photos), False)


def test_reload_keeps_user_choice_and_unchecking_shows_hash_file_folder(
    qtbot: QtBot, qml_app: dict[str, Any], photos: Path,
) -> None:
    manifest = _manifest(photos.parent / "photos.sha256", "a.txt")
    _load(qtbot, qml_app, manifest)
    _child(qml_app, "verifyBaseDirField").setProperty("text", "/elsewhere")
    _load(qtbot, qml_app, manifest)
    assert _preset(qml_app) == ("/elsewhere", True)

    QMetaObject.invokeMethod(_child(qml_app, "customBaseCheck"), "click")

    assert _preset(qml_app) == (str(photos.parent), False)
