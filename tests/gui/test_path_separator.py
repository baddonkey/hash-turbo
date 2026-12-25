"""Path separator setting, its use in Hash, and native path display."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtCore import QObject, QUrl
from pytestqt.qtbot import QtBot

from hash_turbo.gui.hash_view_model import HashViewModel
from hash_turbo.gui.settings_model import SettingsModel
from hash_turbo.gui.verify_view_model import VerifyViewModel


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    path = tmp_path / "content"
    (path / "sub").mkdir(parents=True)
    (path / "sub" / "a.txt").write_text("a", encoding="utf-8")
    return path


def _child(window: QObject, name: str) -> QObject:
    child = window.findChild(QObject, name)
    assert child is not None, name
    return child


@pytest.mark.parametrize(("separator", "sep"), [("posix", "/"), ("windows", "\\")])
def test_hash_writes_selected_separator_and_verify_shows_native(
    qtbot: QtBot, hash_model: HashViewModel, verify_model: VerifyViewModel,
    folder: Path, separator: str, sep: str,
) -> None:
    output = Path(hash_model.defaultOutputPath(str(folder), "sha256"))
    hash_model.addFolder(QUrl.fromLocalFile(str(folder)).toString())
    hash_model.startHash(
        "sha256", "gnu", True, True, str(folder.parent), str(output), separator,
    )
    qtbot.waitUntil(lambda: not hash_model.isHashing, timeout=10_000)
    content = output.read_text(encoding="utf-8")
    assert content.endswith(f"*content{sep}sub{sep}a.txt\n")
    (folder / "sub" / "new.txt").write_text("n", encoding="utf-8")

    verify_model.verify(content, str(output), "", False, "", True, True, True)
    qtbot.waitUntil(lambda: not verify_model.isVerifying, timeout=10_000)

    assert verify_model.passed_count == 1
    new_line = f"NEW     {Path('content', 'sub', 'new.txt')}"
    assert verify_model.resultText.splitlines()[1:] == [new_line]
    if separator == "posix" or os.sep == "\\":
        ok_line = f"OK      {Path('content', 'sub', 'a.txt')}"
        assert verify_model.resultText.splitlines()[0] == ok_line
    assert verify_model.report_path is not None
    report = verify_model.report_path.read_text(encoding="utf-8")
    assert new_line in report


def test_separator_setting_defaults_to_posix_and_persists() -> None:
    model = SettingsModel()
    assert model.pathSeparator == "posix"

    model.pathSeparator = "windows"

    assert SettingsModel().pathSeparator == "windows"


def test_separator_combos_follow_setting(qml_app: dict[str, Any]) -> None:
    combos = [
        _child(qml_app["window"], name)
        for name in ("settingsSepCombo", "hashSepCombo")
    ]
    assert [c.property("currentValue") for c in combos] == ["posix"] * 2

    qml_app["settings_model"].pathSeparator = "windows"

    assert [c.property("currentValue") for c in combos] == ["windows"] * 2


def test_added_folder_fields_use_native_separator(
    qml_app: dict[str, Any], folder: Path,
) -> None:
    qml_app["hash_model"].addFolder(QUrl.fromLocalFile(str(folder)).toString())

    window = qml_app["window"]
    assert qml_app["hash_model"].pendingDisplay == str(folder)
    assert _child(window, "hashBaseDirField").property("text") == str(folder.parent)
    assert _child(window, "hashOutputField").property("text") == str(folder) + ".sha256"


def test_url_to_path_returns_native_path(
    hash_model: HashViewModel, verify_model: VerifyViewModel, folder: Path,
) -> None:
    url = QUrl.fromLocalFile(str(folder)).toString()

    assert hash_model.urlToPath(url) == str(folder)
    assert verify_model.urlToPath(url) == str(folder)
