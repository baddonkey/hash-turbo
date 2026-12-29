"""Speaks the texts with Kokoro, and writes when each sentence is spoken: speak.py [fr|it|rm|de] [training|reel]

Kokoro does not speak German, so that voice comes from the online service of Microsoft Edge (edge-tts).
There is no voice for Rumantsch: its sentences only get the time needed to read them.
"""
import json
import os
import re
import sys
from pathlib import Path

from texts import LANG, SUFFIX, load

BUILD = Path(__file__).resolve().parent / "build"
MODEL = Path(os.environ.get("KOKORO_DIR", BUILD / "kokoro"))
GAP = .28
VOICES = {"en": ("bf_lily", "en-gb"), "fr": ("ff_siwis", "fr-fr"), "it": ("if_sara", "it"),
          "de": ("de-AT-IngridNeural", "edge")}


def spoken(text):
    words = load().SPOKEN
    text = re.sub("«\u00a0?|\u00a0?»", "", text).replace("\u00a0", " ")
    pattern = "|".join(rf"(?<!\w){re.escape(w)}(?!\w)" for w in sorted(words, key=len, reverse=True))
    return re.sub(pattern, lambda m: words[m[0]], text)


def sentences(text):
    return re.split(r"(?<=[.!?:])[ ]+", text)


def phonemes(voice, text, lang):
    """The sounds of a sentence. What SPOKEN has between slashes are sounds already."""
    parts = [p.strip("/") if p.startswith("/") else voice.tokenizer.phonemize(p, lang) if p.strip() else ""
             for p in re.split(r"(/[^/]+/)", text)]
    return re.sub(r" +([.,:;!?])", r"\1", " ".join(p.strip() for p in parts if p.strip()))


def speak_edge(text, name, kind):
    import io

    import edge_tts
    import soundfile as sf
    parts = edge_tts.Communicate(text, name, rate="+0%" if kind == "reel" else "-4%").stream_sync()
    a, rate = sf.read(io.BytesIO(b"".join(p["data"] for p in parts if p["type"] == "audio")), dtype="float32")
    return a.copy(), rate


def speak(voice, part, kind):
    import numpy as np
    name, lang = VOICES[LANG]
    if lang == "edge":
        a, rate = speak_edge(spoken(part), name, kind)
    else:
        sounds = phonemes(voice, spoken(part), lang)
        if "(" in sounds:                   # a change of language, which would be read out
            sys.exit(f"Add to SPOKEN: {part} {sounds}")
        a, rate = voice.create(sounds, voice=name, speed=1.0 if kind == "reel" else .96, lang=lang, is_phonemes=True)
    loud = np.where(np.abs(a) > .006)[0]
    a = a[max(0, loud[0] - 240):loud[-1] + 1800]
    a[-600:] *= np.linspace(1, 0, 600)
    return a, rate


def main(kind):
    texts, english = (getattr(load(lang), kind.upper()) for lang in (LANG, "en"))
    for key in english:                     # the clicks follow the sentences
        if len(sentences(texts[key])) != len(sentences(english[key])):
            sys.exit(f"{LANG} {kind} {key}: not as many sentences as in English")
    wav = BUILD / f"wav{SUFFIX}"
    wav.mkdir(parents=True, exist_ok=True)
    if LANG in VOICES:
        import numpy as np
        import soundfile as sf
        voice = None
        if VOICES[LANG][1] != "edge":
            from kokoro_onnx import Kokoro
            voice = Kokoro(str(MODEL / "kokoro-v1.0.onnx"), str(MODEL / "voices-v1.0.bin"))
    info = {}
    for key in english:
        out, cues, t = [], [], 0.0
        for part in sentences(texts[key]):
            if LANG in VOICES:
                a, rate = speak(voice, part, kind)
                out += [a, np.zeros(int(GAP * rate))]
                d = len(a) / rate
            else:
                d = max(1.6, .6 + len(part) / 16)
            cues.append((round(t, 3), round(t + d, 3), part))
            t += d + GAP
        if out:
            sf.write(str(wav / f"{kind[0]}_{key}.wav"), np.concatenate(out[:-1]), rate)
        info[f"{kind[0]}_{key}"] = {"d": t - GAP, "cues": cues}
    (BUILD / f"{kind}{SUFFIX}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(kind, LANG, round(sum(v["d"] for v in info.values()), 1), "s")


if __name__ == "__main__":
    for name in [a for a in sys.argv[1:] if a in ("training", "reel")] or ("training", "reel"):
        main(name)
