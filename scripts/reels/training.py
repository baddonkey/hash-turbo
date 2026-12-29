"""What happens in the training video"""
import hashlib

import rig

rig.start("training", "T")
folder = rig.make_files()
messy = rig.make_messy()
ui = rig.Ui(1400, 925)
r = rig.Rec(ui, "training", "training")
m = ui.models
hash_file = rig.DEMO / "Sample Archive.sha256"


def expect(model, text):
    log = m[model].logText
    if text not in log:
        r.fail(log)


def result_lines(*words):
    """Where these lines are in the result"""
    area = ui.kind("TextArea")[-1]
    lines = area.property("text").splitlines()
    x, y, w, _ = ui.rect(area)
    h = area.property("contentHeight") / len(lines)
    return [(x + 6, y + 8 + i * h, min(w, ui.size[0] - x - 40) - 12, h)
            for word in words for i, s in enumerate(lines) if s.startswith(word)]


r.step("t_intro", card="title")
words = ("Meet you at 8", "Meet you at 9")
r.step("t_what", card="fingerprint", pairs=[[w, hashlib.sha256(w.encode()).hexdigest()] for w in words])

r.step("t_win")
tabs = [ui.obj(n) for n in ("tabHash", "tabVerify", "tabSanitize", "tabSettings")]
r.highlight(*tabs, start=.4, end=r.at(2) - .2, pad=0)
r.cue(1)
for tab in tabs:
    r.move(tab, .6)
r.cue(2)
r.move(tabs[0])

r.step("t_hash1")
r.click(ui.label("Add Folder"), real=False)
r.cue(0, 2.2)
m["hashModel"].addFolder(ui.url(folder))
r.run(.4)
r.cue(1)
r.move(ui.label("Add Files"))
r.cue(1, 2.4)
r.move((760, 170))
r.step("t_hash2")
r.highlight(ui.obj("hashBaseDirField"), start=.7, end=r.at(1) - .1)
r.highlight(ui.obj("hashOutputField"), start=2.4)
r.move(ui.obj("hashBaseDirField"))
r.cue(0, 2.2)
r.move(ui.center(ui.obj("hashOutputField"), .35))
r.step("t_hash3")
r.move(ui.label("Recursive"))
r.highlight(ui.label("Recursive"), end=r.at(1) - .1, pad=2)
r.cue(1, .5)
r.move(ui.label("Relative paths"))
r.highlight(ui.label("Relative paths"), start=r.at(1) + .5, pad=2)
r.step("t_hash4")
r.move(ui.obj("algoCombo"))
r.cue(1)
r.click(after=.4)
r.move(ui.label("sha512", last=True), .7)
r.move(ui.label("blake2b", last=True), .7)
r.click(ui.label("sha256", last=True))
if ui.obj("algoCombo").property("currentText") != "sha256":
    r.fail("algorithm")
r.step("t_hash5")
r.click(ui.kind("ComboBox")[1], after=.5)
r.move(ui.label("BSD", last=True))
r.cue(1)
r.click(ui.label("GNU", last=True))
r.step("t_hash6")
r.click(ui.obj("hashBtn"), after=0)
r.work()
expect("hashModel", "7 hash")
area = ui.rect(ui.kind("TextArea")[-1])
r.highlight(*result_lines(""), start=r.at(1), pad=4)
r.cue(1, .4)
r.move((180, area[1] + 40))
r.cue(2, 1.4)
r.move((680, area[1] + 40), .9)
r.step("t_hash7")
r.cue(1)
r.move(ui.label("Open"))
r.highlight(ui.label("Open"), start=r.at(1) + .3, pad=4)

r.step("t_ver1")
r.cue(1)
r.click(ui.obj("tabVerify"))
r.click(ui.label("Load Hash File"), real=False)
r.cue(1, 3.4)
m["verifyModel"].loadFile(ui.url(hash_file))
r.work()
r.step("t_ver2")
r.move((900, 180))
r.cue(2, 1.2)
r.move(ui.label("Custom base dir"))
r.highlight(ui.label("Custom base dir"), start=r.at(2) + 1.2, pad=2)
r.step("t_ver3")
r.click(ui.obj("verifyBtn"), after=0)
r.work()
expect("verifyModel", "Passed: 7  Failed: 0  Missing: 0  New: 0")
r.cue(2)
r.highlight(*result_lines("OK"), start=r.at(2), pad=3)
r.step("t_ver4", card="damage")
rig.damage(folder)
r.step("t_ver5")
r.click(ui.obj("verifyBtn"), after=0)
r.work()
expect("verifyModel", "Passed: 5  Failed: 1  Missing: 1  New: 1")
for i, word in enumerate(("FAILED", "MISSING", "NEW"), 1):
    rect = result_lines(word)[0]
    r.highlight(rect, start=r.at(i), end=r.at(i + 1) - .1 if i < 3 else None, pad=1)
    r.cue(i, -.3)
    r.move((430, rect[1] + rect[3] / 2), .5)
r.step("t_ver6")
r.cue(1)
r.click(ui.label("Open Report"), after=.3)
r.step("t_ver7")
r.move(ui.label("Detect new files"))
r.highlight(ui.label("Detect new files"), start=.8, end=r.at(1), pad=2)
r.cue(1)
r.move(ui.label("Binary mode only"), 1.2)

r.step("t_san1")
r.cue(1)
r.click(ui.obj("tabSanitize"))
r.cue(2)
r.click(ui.label("Load Hash File"), real=False)
m["sanitizeModel"].loadFile(ui.url(messy))
r.work()
r.step("t_san2")
source = ui.kind("TextArea")[0]
r.move((860, 170), .6)
r.move((860, 215), 2.5)
r.step("t_san3")
combos = dict(zip(("format", "separator", "case", "sort"), ui.kind("ComboBox")))
r.choose(combos["format"], "BSD")
r.choose(combos["separator"], "POSIX (/)")
r.choose(combos["case"], "Lowercase")
r.cue(1)
r.choose(combos["sort"], "By path")
r.step("t_san4")
r.click(ui.center(ui.label("Strip prefix:"), .15))
field = min(ui.kind("TextField"), key=lambda i: abs(ui.rect(i)[1] - ui.rect(ui.label("Strip prefix:"))[1]))
r.click(field, after=.1)
r.type("D:\\Backup")
r.cue(1)
r.click(ui.center(ui.label("Deduplicate"), .15))
r.step("t_san5")
r.click(ui.obj("transformBtn"), after=0)
r.work()
expect("sanitizeModel", "6 entries")
if "BACKUP" in m["sanitizeModel"].outputText.upper():
    r.fail("prefix not removed")

r.step("t_set1")
r.click(ui.obj("tabSettings"))
boxes = ui.kind("ComboBox")
r.cue(1)
for box in boxes[:3]:
    r.move(box, .8)
r.step("t_set2")
r.click(boxes[4], after=.6)
r.click(ui.label("dark", last=True))
r.cue(1)
r.move(boxes[5])
r.cue(2)
r.click(after=1.2)
r.finish()
r.click(ui.label("English", last=True))
r.step("t_set3")
patterns = ui.kind("TextArea")[-1]
flick = max((i for i in ui.items() if "Flickable" in i.metaObject().className()), key=lambda i: i.property("contentHeight"))
end = max(0, flick.property("contentHeight") - flick.height())
for i in range(1, 16):
    flick.setProperty("contentY", end * i / 15)
    ui.pause(20)
    r.snap()
r.move(ui.center(patterns, .15, .4))
r.highlight(patterns, start=1.4)

rig.make_files()
(folder / "documents/todo.txt").unlink()
lines = []
for args in (("hash", "Sample Archive", "-r", "-o", "archive.sha256"), ("verify", "archive.sha256")):
    out, code = rig.cli(*args)
    if code:
        r.fail(str(out))
    lines += [["$", "hash-turbo " + " ".join(f'"{a}"' if " " in a else a for a in args)]] + [["", s] for s in out]
r.step("t_cli1", card="terminal", lines=lines)
rig.damage(folder)
out, code = rig.cli("verify", "archive.sha256")
if code != 1:
    r.fail(f"exit code {code}")
r.step("t_cli2", card="terminal", lines=[["$", "hash-turbo verify archive.sha256"]] + [["", s] for s in out]
       + [["$", "echo $?"], ["", str(code)]])
r.step("t_outro", card="outro")
r.save()
