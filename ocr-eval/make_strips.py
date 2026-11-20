"""Cut each page image into N horizontal strips at the emptiest row near each cut (no overlap).

python make_strips.py SRC_DIR DST_DIR N   ->  DST_DIR/<page>/<k>.png
"""
import sys
from pathlib import Path
from PIL import Image

src, dst, n = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
for f in sorted(src.glob("*.png")):
    im = Image.open(f).convert("L")
    w, h = im.size
    px = im.load()
    ink = [sum(1 for x in range(0, w, 2) if px[x, y] < 128) for y in range(h)]
    cuts = [0]
    for k in range(1, n):
        target = h * k // n
        lo, hi = max(cuts[-1] + 50, target - h // (4 * n)), min(h - 50, target + h // (4 * n))
        cuts.append(min(range(lo, hi), key=lambda y: (sum(ink[max(0, y - 3): y + 4]), abs(y - target))))
    cuts.append(h)
    d = dst / f.stem
    d.mkdir(parents=True, exist_ok=True)
    for k in range(n):
        im.crop((0, cuts[k], w, cuts[k + 1])).save(d / f"{k}.png")
    print(f.stem, cuts)
