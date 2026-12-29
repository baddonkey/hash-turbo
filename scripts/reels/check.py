"""Streams, length and loudness of a video, and 16 of its pictures on one sheet: check.py VIDEO.mp4 SHEET.png"""
import sys

import av
import numpy as np
from PIL import Image

path, sheet = sys.argv[1:3]
with av.open(path) as c:
    kinds = [s.type for s in c.streams]
    v, a = c.streams.video[0], c.streams.audio[0]
    x = np.concatenate([f.to_ndarray().mean(0) for f in c.decode(a)])
    rate, length = a.rate, float(v.duration * v.time_base)
    big = (v.width, v.height)
with av.open(path) as c:                    # every picture, in order and without gaps
    times = [f.pts * f.time_base for f in c.decode(video=0)]
gaps = sum(abs(float(q - p) - 1 / 30) > .001 for p, q in zip(times, times[1:]))
print(path, big, kinds, "video", round(length, 2), "audio", round(len(x) / rate, 2), "pictures", len(times), "gaps", gaps,
      "peak", round(float(abs(x).max()), 3), "clipped", int((abs(x) >= .999).sum()))
assert kinds == ["video", "audio"], "only picture and sound, no subtitle track"
assert gaps == 0 and abs(length - len(x) / rate) < .2
w, h, cols = (480, 270, 4) if big[0] > big[1] else (240, 427, 8)
im = Image.new("RGB", (w * cols, h * (16 // cols)))
with av.open(path) as c:
    for i in range(16):
        t = length * (i + .45) / 16
        c.seek(int(t * 1e6))
        for f in c.decode(video=0):
            if f.time >= t:
                break
        im.paste(f.to_image().resize((w, h)), (i % cols * w, i // cols * h))
im.save(sheet)
