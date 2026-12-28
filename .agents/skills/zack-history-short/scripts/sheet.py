# python sheet.py <dir> <out.jpg> <cols> name1,name2,...   -> labelled contact sheet
import sys, os
from PIL import Image, ImageDraw, ImageFont
d, out, cols, names = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4].split(",")
ims = []
for n in names:
    p = n if os.path.exists(n) else os.path.join(d, n + ".png")
    ims.append((os.path.basename(n).replace(".png", "").replace(".jpg", ""), Image.open(p).convert("RGB")))
w = max(i.width for _, i in ims); h = max(i.height for _, i in ims)
rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (cols * w, rows * (h + 22)), (0, 0, 0)); dr = ImageDraw.Draw(S)
try: f = ImageFont.truetype("arialbd.ttf", 15)
except Exception: f = ImageFont.load_default()
for k, (n, im) in enumerate(ims):
    x, y = (k % cols) * w, (k // cols) * (h + 22)
    dr.text((x + 5, y + 3), n.upper().replace("_", " "), fill=(255, 230, 80), font=f)
    S.paste(im.resize((w, h)), (x, y + 22))
S.save(out, quality=88); print(out, S.size)
