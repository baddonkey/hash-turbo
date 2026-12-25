"""View models must not change their Qt metaobject at runtime.

Connecting a signal to a method that is not declared as ``@Slot`` makes
PySide give that instance its own metaobject.  QML caches metaobjects by
address, so once such an instance is freed, another view model can pick up
its stale cache entry: signals go missing or the process segfaults.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import shiboken6
from PySide6.QtCore import QObject, QUrl
from pytestqt.qtbot import QtBot

from hash_turbo.gui.hash_view_model import HashViewModel
from hash_turbo.gui.sanitize_view_model import SanitizeViewModel
from hash_turbo.gui.settings_model import SettingsModel
from hash_turbo.gui.verify_view_model import VerifyViewModel

_ENTRY = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 *empty.txt\n"


def _metaobject_address(obj: QObject) -> int:
    return int(shiboken6.getCppPointer(obj.metaObject())[0])


@pytest.mark.parametrize(
    "model_type", [HashViewModel, VerifyViewModel, SanitizeViewModel, SettingsModel],
)
def test_metaobject_two_instances_share_one(model_type: type[QObject]) -> None:
    first, second = model_type(), model_type()

    assert _metaobject_address(first) == _metaobject_address(second)


def test_metaobject_hash_run_unchanged(
    qtbot: QtBot, hash_model: HashViewModel, populated_dir: Path,
) -> None:
    before = _metaobject_address(hash_model)
    hash_model.addFolder(QUrl.fromLocalFile(str(populated_dir)).toString())

    hash_model.startHash("sha256", "gnu", True, True, str(populated_dir), "")
    qtbot.waitUntil(lambda: not hash_model.isHashing, timeout=10_000)

    assert _metaobject_address(hash_model) == before


def test_metaobject_verify_run_unchanged(
    qtbot: QtBot, verify_model: VerifyViewModel, tmp_path: Path,
) -> None:
    before = _metaobject_address(verify_model)

    verify_model.verify(_ENTRY, "", str(tmp_path), True, "", False, True, True)
    qtbot.waitUntil(lambda: not verify_model.isVerifying, timeout=10_000)

    assert _metaobject_address(verify_model) == before


def test_metaobject_sanitize_run_unchanged(sanitize_model: SanitizeViewModel) -> None:
    before = _metaobject_address(sanitize_model)

    sanitize_model.transform(_ENTRY, "bsd", "keep", "", "lower", "none", False, False, "lf")

    assert _metaobject_address(sanitize_model) == before
