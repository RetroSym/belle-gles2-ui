#!/usr/bin/env python3
"""Makes demo/FlowDemo (albums.txt and covers) to copy to the phone's E: drive.

  python3 make_demo.py            20 painted sample covers
  python3 make_demo.py FOLDER     your own .jpg / .png covers, named "Artist - Title.jpg"

Needs Pillow.
"""
import colorsys, pathlib, sys
from PIL import Image, ImageDraw

out = pathlib.Path(__file__).parent / "demo" / "FlowDemo"
(out / "covers").mkdir(parents=True, exist_ok=True)


def sample(i):
    im = Image.new("RGB", (400, 400))
    d = ImageDraw.Draw(im)
    a, b = (tuple(int(c * 255) for c in colorsys.hsv_to_rgb((i * 0.137 + k) % 1, 0.65, 0.85)) for k in (0, 0.12))
    for y in range(400):
        d.line((0, y, 400, y), fill=tuple(p + (q - p) * y // 400 for p, q in zip(a, b)))
    r = 60 + i * 23 % 80
    d.ellipse((200 - r, 200 - r, 200 + r, 200 + r), outline="white", width=10)
    return im


if len(sys.argv) > 1:
    files = sorted(p for p in pathlib.Path(sys.argv[1]).iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    albums = [(p.stem.partition(" - ")[2] or p.stem, p.stem.partition(" - ")[0], Image.open(p).convert("RGB")) for p in files]
else:
    albums = [("Sample album %d" % (i + 1), "Sample artist", sample(i)) for i in range(20)]

with open(out / "albums.txt", "w", encoding="utf-8", newline="\n") as f:
    for i, (title, artist, im) in enumerate(albums, 1):
        s = min(im.size)
        x, y = (im.width - s) // 2, (im.height - s) // 2
        im.crop((x, y, x + s, y + s)).resize((400, 400)).save(out / "covers" / ("%08x.jpg" % i), quality=88)
        f.write("\t".join(["%08x" % i, title, artist, "First song", "Second song"]) + "\n")
print("%d albums in %s" % (len(albums), out))
