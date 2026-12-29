"""What happens in the product reel: reel.py [fr|it|rm|de] [tall]"""
import sys

import rig
from rig import tr

TALL = "tall" in sys.argv
rig.start("reel-tall" if TALL else "reel", "SNOPY" if TALL else "RKLMX")
folder = rig.make_files()
messy = rig.make_messy()
ui = rig.Ui(*((920, 1062) if TALL else (1400, 925)))
r = rig.Rec(ui, "reel-tall" if TALL else "reel", "reel")
m = ui.models
hash_file = rig.DEMO / "Sample Archive.sha256"

r.step("r_hook", card="hook")
r.step("r_meet", card="meet")
r.step("r_hash")
r.click(ui.label(tr("Add Folder")), real=False, after=0)
m["hashModel"].addFolder(ui.url(folder))
r.run(.3)
r.click(ui.obj("hashBtn"), after=0)
r.work()
if len(hash_file.read_text().splitlines()) != len(rig.FILES):
    r.fail("checksum file")
r.finish()

ui.window.setProperty("testTabIndex", 1)
m["verifyModel"].loadFile(ui.url(hash_file))
ui.pause(700)
rig.damage(folder)
r.step("r_verify")
r.click(ui.obj("verifyBtn"), after=0)
r.work()
if tr("Done. Passed: {}  Failed: {}  Missing: {}  New: {}").format(5, 1, 1, 1) not in m["verifyModel"].logText:
    r.fail(m["verifyModel"].logText)
r.finish()

ui.window.setProperty("testTabIndex", 0)
ui.pause(400)
r.step("r_algo")
r.click(ui.obj("algoCombo"), after=.5)
r.move(ui.label("sha512", last=True), .8)
r.move(ui.label("blake2b", last=True), .8)
r.finish()
r.click(ui.label("sha256", last=True))

ui.window.setProperty("testTabIndex", 2)
m["sanitizeModel"].loadFile(ui.url(messy))
ui.pause(700)
for combo, i in zip(ui.kind("ComboBox"), (1, 1, 1, 1)):
    combo.setProperty("currentIndex", i)
ui.label(tr("Deduplicate")).setProperty("checked", True)
ui.pause(500)
r.step("r_sanitize")
r.cue(1)
r.click(ui.obj("transformBtn"), after=0)
r.work()
if tr("Done. {} entries.").format(6) not in m["sanitizeModel"].logText:
    r.fail(m["sanitizeModel"].logText)
r.finish()

rig.make_files()
(folder / "documents/todo.txt").unlink()
lines = []
for args in (("hash", "Sample Archive", "-r", "-o", "archive.sha256"), ("verify", "archive.sha256")):
    out, code = rig.cli(*args)
    if code:
        r.fail(str(out))
    lines += [["$", "hash-turbo " + " ".join(f'"{a}"' if " " in a else a for a in args)]] + [["", s] for s in out]
r.step("r_cli", card="terminal", lines=lines)
r.step("r_platforms", card="platforms")
r.step("r_cta", card="cta")
r.save()
