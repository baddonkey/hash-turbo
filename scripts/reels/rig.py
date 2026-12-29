"""The real hash-turbo window with invented files, on a drive letter of its own. Records it frame by frame.

Nothing personal can get into the pictures: files, settings and profile are throwaway ones, and every picture is checked
for the name and the folders of the user.
"""
import atexit
import hashlib
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

from texts import LANG, LANGS, SUFFIX

REPO = Path(__file__).resolve().parents[2]
BUILD = Path(__file__).resolve().parent / "build"
FPS = 30
_private = [str(Path.home()).lower(), Path.home().name.lower(), str(REPO).lower(), REPO.as_posix().lower()]


def start(name, letters):
    """Throwaway folders for this recording, shown as LETTER:/Demo. Each language has its own letter."""
    letter = letters[LANGS.index(LANG)]
    global WORK, DEMO, PROFILE
    WORK, DEMO = BUILD / f"work-{name}{SUFFIX}", Path(f"{letter}:/Demo")
    shutil.rmtree(WORK, ignore_errors=True)
    PROFILE = WORK / "profile"
    PROFILE.mkdir(parents=True)
    if Path(f"{letter}:/").exists():
        sys.exit(f"Drive {letter}: is in use")
    (WORK / "drive/Demo").mkdir(parents=True)
    subprocess.run(["subst", f"{letter}:", str(WORK / "drive")], check=True)
    atexit.register(lambda: subprocess.run(["subst", f"{letter}:", "/D"], check=False))
    os.environ.update(USERPROFILE=str(PROFILE), HOME=str(PROFILE), APPDATA=str(PROFILE / "AppData/Roaming"),
                      QT_QPA_PLATFORM="offscreen", QT_QPA_FONTDIR="C:/Windows/Fonts", QT_SCALE_FACTOR="1.5",
                      QT_QUICK_CONTROLS_STYLE="Material", PYTHONUTF8="1")
    assert Path.home() == PROFILE
    sys.path.insert(0, str(REPO / "src"))


FILES = {"documents/manual.pdf": 900, "documents/notes.txt": 3, "music/demo song.wav": 5200, "photos/harbour.jpg": 2400,
         "photos/lake.jpg": 2100, "photos/mountain.jpg": 2600, "videos/clip 01.mp4": 9000}


def make_files():
    """Invented files with random content, always the same"""
    folder = DEMO / "Sample Archive"
    for i, (name, kb) in enumerate(FILES.items()):
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_bytes(random.Random(i).randbytes(kb * 1024))
    return folder


def damage(folder):
    data = bytearray((folder / "photos/lake.jpg").read_bytes())
    data[1000] ^= 1
    (folder / "photos/lake.jpg").write_bytes(data)
    (folder / "music/demo song.wav").unlink()
    (folder / "documents/todo.txt").write_text("invented sample")


def make_messy():
    """A checksum file as it could come from another tool"""
    names = ["photos/lake.jpg", "documents/notes.txt", "videos/clip 01.mp4", "photos/harbour.jpg", "documents/notes.txt",
             "documents/manual.pdf", "music/demo song.wav"]
    lines = []
    for n in names:
        digest = hashlib.sha256(random.Random(list(FILES).index(n)).randbytes(FILES[n] * 1024)).hexdigest().upper()
        lines.append(f"{digest} *D:\\Backup\\{n}".replace("/", "\\"))
    path = DEMO / "old-backup.sha256"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def tr(text):
    """The wording of the app in the language of the video"""
    from hash_turbo.i18n import _
    return _(text)


def cli(*args):
    """What the real command prints, and its exit code"""
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p))
    r = subprocess.run([sys.executable, "-m", "hash_turbo.cli.app", *args], cwd=DEMO, env=env, capture_output=True,
                       encoding="utf-8")
    text = (r.stdout + r.stderr).strip()
    check_private(text)
    return text.splitlines(), r.returncode


def check_private(text):
    found = [p for p in _private if p in text.lower()]
    if found:
        print("Private data in the picture:", text[:300], flush=True)
        subprocess.run(["subst", str(DEMO)[:2], "/D"], check=False)
        os._exit(1)


class Ui:
    def __init__(self, width, height):
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        QDesktopServices.openUrl = staticmethod(lambda url: True)     # never opens an editor
        from hash_turbo.infra.settings_store import SettingsStore
        assert PROFILE in SettingsStore().path.parents
        SettingsStore().set_value("theme", "dark")
        SettingsStore().set_value("language", LANG)
        from PySide6.QtGui import QFont
        from PySide6.QtWebEngineQuick import QtWebEngineQuick
        from PySide6.QtWidgets import QApplication
        from hash_turbo.gui.app import GuiApp
        QtWebEngineQuick.initialize()
        app, font = QApplication([]), QFont("Segoe UI", 9)      # the offscreen platform does not know the system font
        app.setFont(font)
        self.app, self.engine, self.models = GuiApp._create_engine()
        self.url = lambda p: QUrl.fromLocalFile(str(p)).toString()
        self.window = self.engine.rootObjects()[0]
        self.window.resize(width, height)
        self.size = (width, height)
        self.pause(900)
        self.fix_lists()

    def fix_lists(self):
        """The offscreen platform does not draw lists with a shadow correctly, so they get none"""
        from PySide6.QtCore import QObject
        from PySide6.QtQml import QQmlExpression, qmlContext
        for combo in self.window.findChildren(QObject):
            if "ComboBox" in combo.metaObject().className():
                e = QQmlExpression(qmlContext(combo), combo, "popup.background.layer.enabled = false")
                e.evaluate()
                if e.hasError():
                    sys.exit(e.error().toString())

    def scroll_left(self):
        for i in self.items():
            if "Flickable" in i.metaObject().className():
                i.setProperty("contentX", 0)

    def pause(self, ms):
        end = time.monotonic() + ms / 1000
        while time.monotonic() < end:
            self.app.processEvents()
            time.sleep(.002)

    def busy(self):
        m = self.models
        return (m["hashModel"].isHashing or m["verifyModel"].isVerifying or m["verifyModel"].isLoading
                or m["sanitizeModel"].isSanitizing or m["sanitizeModel"].isLoading)

    def items(self, item=None):
        for child in (item or self.window.contentItem()).childItems():
            if child.isVisible():
                yield child
                yield from self.items(child)

    def obj(self, name):
        return next(i for i in self.items() if i.objectName() == name)

    def label(self, text, last=False):
        found = [i for i in self.items() if i.property("text") == text and i.width() > 0]
        if not found:
            raise LookupError(text)
        return found[-1 if last else 0]

    def kind(self, name):
        """Visible items of a class, from top to bottom"""
        return sorted((i for i in self.items() if name in i.metaObject().className()), key=lambda i: self.rect(i)[1::-1])

    def rect(self, item):
        from PySide6.QtCore import QPointF
        p = item.mapToScene(QPointF(0, 0))
        return p.x(), p.y(), item.width(), item.height()

    def center(self, item, dx=.5, dy=.5):
        x, y, w, h = self.rect(item)
        return x + w * dx, y + h * dy


class Rec:
    def __init__(self, ui, out, voice):
        self.ui, self.out = ui, BUILD / f"{out}{SUFFIX}"
        self.say = json.loads((BUILD / f"{voice}{SUFFIX}.json").read_text(encoding="utf-8"))
        shutil.rmtree(self.out, ignore_errors=True)
        self.out.mkdir()
        self.steps, self.seen, self.pos = [], {}, (ui.size[0] * .55, ui.size[1] * .6)

    def step(self, id, card=None, **data):
        self.finish()
        self.done = False
        self.cur = dict(id=id, card=card, hl=[], frames=[], **data)
        self.steps.append(self.cur)
        self.audio = self.say[id]["d"]
        if card is None:
            self.snap()

    def finish(self):
        if self.steps and self.cur["card"] is None and not self.done:
            self.done = True
            self.hold(max(int((self.audio + .45) * FPS) - self.n(), 6) / FPS)

    def n(self):
        return sum(f[4] for f in self.cur["frames"])

    def snap(self, count=1, click=0):
        im = self.ui.window.grabWindow()
        key = hashlib.md5(im.constBits()).hexdigest()
        if key not in self.seen:
            check_private("\n".join(str(i.property("text")) for i in self.ui.items() if i.property("text")))
            self.seen[key] = f"{len(self.seen):05}.jpg"
            im.save(str(self.out / self.seen[key]), "JPG", 96)
        self.cur["frames"].append([self.seen[key], round(self.pos[0], 1), round(self.pos[1], 1), click, count])

    def hold(self, seconds):
        if int(seconds * FPS) > 0:
            self.snap(int(seconds * FPS))

    def cue(self, i, plus=0.0):
        """Wait until this sentence is spoken"""
        n = int((self.say[self.cur["id"]]["cues"][i][0] + plus) * FPS) - self.n()
        if n > 0:
            self.snap(n)

    def run(self, seconds):
        for _ in range(int(seconds * FPS)):
            self.ui.pause(25)
            self.snap()

    def work(self):
        """Until the worker is done. Longer waits are cut, like the retries for a missing file."""
        for _ in range(FPS // 2):
            if self.ui.busy():
                self.run(.034)
        while self.ui.busy():
            self.ui.pause(20)
        self.ui.pause(200)
        self.ui.scroll_left()
        self.run(.3)

    def move(self, target, seconds=None):
        from PySide6.QtCore import QPoint
        from PySide6.QtTest import QTest
        x0, y0 = self.pos
        x, y = target if isinstance(target, tuple) else self.ui.center(target)
        n = max(2, int((seconds or min(.9, .35 + math.hypot(x - x0, y - y0) / 1500)) * FPS))
        for i in range(1, n + 1):
            e = (i / n) ** 2 * (3 - 2 * i / n)
            self.pos = (x0 + (x - x0) * e, y0 + (y - y0) * e)
            QTest.mouseMove(self.ui.window, QPoint(round(self.pos[0]), round(self.pos[1])))
            self.ui.pause(8)
            self.snap()

    def click(self, target=None, real=True, after=.25):
        from PySide6.QtCore import QPoint, Qt
        from PySide6.QtTest import QTest
        if target is not None:
            self.move(target)
        for i in range(1, 5):
            self.snap(1, i)
        if real:
            QTest.mouseClick(self.ui.window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier,
                             QPoint(round(self.pos[0]), round(self.pos[1])))
        for i in range(5, 13):
            self.ui.pause(25)
            self.snap(1, i)
        self.run(after)

    def choose(self, combo, text, after=.2):
        """Open a list and click an entry"""
        self.click(combo, after=.35)
        self.click(self.ui.label(text, last=True), after=after)
        self.ui.pause(200)
        self.snap()
        if text not in (combo.property("displayText"), combo.property("currentText")):
            self.fail(f"{text} not chosen")

    def type(self, text):
        from PySide6.QtTest import QTest
        for c in text:
            QTest.keyClick(self.ui.window, c)
            self.ui.pause(12)
            self.snap(2)

    def highlight(self, *items, start=0.0, end=None, pad=6):
        rects = [i if isinstance(i, tuple) else self.ui.rect(i) for i in items]
        x, y = min(r[0] for r in rects), min(r[1] for r in rects)
        x2, y2 = max(r[0] + r[2] for r in rects), max(r[1] + r[3] for r in rects)
        self.cur["hl"].append([x - pad, y - pad, x2 - x + 2 * pad, y2 - y + 2 * pad, start, end])

    def at(self, i):
        return self.say[self.cur["id"]]["cues"][i][0]

    def fail(self, why):
        """Better no video than a wrong one"""
        print("Wrong:", why, flush=True)
        self.close(1)

    def save(self):
        self.finish()
        (self.out / "timeline.json").write_text(json.dumps(dict(size=self.ui.size, steps=self.steps)), encoding="utf-8")
        print(self.out.name, len(self.seen), "pictures", flush=True)
        self.close(0)

    def close(self, code):
        subprocess.run(["subst", str(DEMO)[:2], "/D"], check=False)
        os._exit(code)
