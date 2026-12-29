# Product reel and training video

Scripts for the product reel (landscape and vertical) and the detailed training video, in dark mode. They
record the real hash-turbo window with invented files. Your own settings and files are neither used nor shown: the
recording stops if your user name, your home folder or the folder of the repository appears in a picture.

The captions are part of the picture, at the very bottom. There are no subtitle files.

Languages: English, German (`de`), French (`fr`), Italian (`it`) and Rumantsch (`rm`), with the app in the same language.
Kokoro does not speak German, so that voice comes from the online service of Microsoft Edge, which gets the spoken texts.
There is no voice for Rumantsch, so those videos have captions and music only.

Windows only, because of the fonts and `subst`: the invented files get a drive letter of their own while recording
(`J:` to `P:` and `R:` to `Y:`, which must be free). Everything generated goes to `scripts/reels/build` and `video-out`, which are
not in Git.

## Setup

```shell
pip install -e .
pip install av pillow numpy
```

The voice needs `pip install kokoro-onnx soundfile` (German: `pip install edge-tts soundfile`), best in an environment of its own. Download `kokoro-v1.0.onnx` and
`voices-v1.0.bin` from the [releases of kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/releases) to
`scripts/reels/build/kokoro`, or set `KOKORO_DIR` to their folder.

## Build

```shell
python scripts/reels/speak.py
python scripts/reels/reel.py
python scripts/reels/reel.py tall
python scripts/reels/training.py
python scripts/reels/compose.py reel video-out/hash-turbo-Reel.mp4
python scripts/reels/compose.py reel-tall video-out/hash-turbo-Reel-vertical.mp4
python scripts/reels/compose.py training video-out/hash-turbo-Training.mp4
python scripts/reels/check.py video-out/hash-turbo-Reel.mp4 scripts/reels/build/check.png
```

For another language, add it to the first three scripts, and to the name for `compose.py`:

```shell
python scripts/reels/speak.py fr
python scripts/reels/reel.py fr
python scripts/reels/training.py fr
python scripts/reels/compose.py reel-fr video-out/hash-turbo-Reel.fr.mp4
python scripts/reels/compose.py training-fr video-out/hash-turbo-Training.fr.mp4
```

All recordings can run at the same time, and so can all `compose.py` (`WORKERS` limits their processes). The
clicks follow the voice: after changing `texts.py`, run everything again.

For still pictures instead of a video, add step ids, or `all`:
`python scripts/reels/compose.py reel scripts/reels/build/still r_hook r_meet`

| File | Content |
|---|---|
| `texts.py`, `texts_fr.py`, ... | everything that is said, the captions and the words on the cards |
| `speak.py` | the voice |
| `rig.py` | the window, the invented files and the recorder |
| `reel.py`, `training.py` | what happens in each video |
| `compose.py` | cards, captions, sound and rendering |
| `music.py` | the music, generated |
| `check.py` | checks a finished video |
