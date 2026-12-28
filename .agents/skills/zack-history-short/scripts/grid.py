"""Contact sheet of preview frames: python grid.py <dir> <out.jpg> <first> <last> [cols]"""
import sys, os
from PIL import Image, ImageDraw
d, out, f0, f1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); cols = int(sys.argv[5]) if len(sys.argv) > 5 else 12
fs = sorted(x for x in os.listdir(d) if f0 <= int(x[2:6]) <= f1)
w, h = 120, 213; rows = (len(fs) + cols - 1) // cols
im = Image.new("RGB", (cols * w, rows * h), (0, 0, 0)); dr = ImageDraw.Draw(im)
for i, f in enumerate(fs):
    t = Image.open(os.path.join(d, f)).resize((w, h)); x, y = (i % cols) * w, (i // cols) * h
    im.paste(t, (x, y)); dr.text((x + 3, y + 2), f[2:6], fill=(255, 230, 0))
im.save(out, quality=85); print(out, len(fs))
