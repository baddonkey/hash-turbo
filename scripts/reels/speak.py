"""Speaks texts.py with Kokoro, and writes when each sentence is spoken: speak.py [training|reel]"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from texts import REEL, TRAINING

BUILD = Path(__file__).resolve().parent / "build"
MODEL = Path(os.environ.get("KOKORO_DIR", BUILD / "kokoro"))
GAP = .28
SPOKEN = {  # the captions keep the spelling on the left
    "hash-turbo": "hash turbo", "sha256sum": "shah two five six sum", "SHA-256": "shah two fifty six",
    "SHA-512": "shah five twelve", "BLAKE2": "blake two", "MD5": "M D five", "GNU": "G N U", "BSD": "B S D",
    "macOS": "mac O S", "Thumbs.db": "thumbs dot D B", "base dir": "base dur",
}


def spoken(text):
    for written, said in SPOKEN.items():
        text = text.replace(written, said)
    return text


def main(kind):
    texts = {"training": TRAINING, "reel": REEL}[kind]
    (BUILD / "wav").mkdir(parents=True, exist_ok=True)
    voice = Kokoro(str(MODEL / "kokoro-v1.0.onnx"), str(MODEL / "voices-v1.0.bin"))
    info = {}
    for key, text in texts.items():
        out, cues, t = [], [], 0.0
        for part in re.split(r"(?<=[.!?:])\s+", text):
            a, rate = voice.create(spoken(part), voice="bf_lily", speed=1.0 if kind == "reel" else .96, lang="en-gb")
            loud = np.where(np.abs(a) > .006)[0]
            a = a[max(0, loud[0] - 240):loud[-1] + 1800]
            a[-600:] *= np.linspace(1, 0, 600)
            cues.append((round(t, 3), round(t + len(a) / rate, 3), part))
            out += [a, np.zeros(int(GAP * rate))]
            t += len(a) / rate + GAP
        a = np.concatenate(out[:-1])
        sf.write(str(BUILD / f"wav/{kind[0]}_{key}.wav"), a, rate)
        info[f"{kind[0]}_{key}"] = {"d": len(a) / rate, "cues": cues}
    (BUILD / f"{kind}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(kind, round(sum(v["d"] for v in info.values()), 1), "s")


if __name__ == "__main__":
    for name in sys.argv[1:] or ("training", "reel"):
        main(name)
