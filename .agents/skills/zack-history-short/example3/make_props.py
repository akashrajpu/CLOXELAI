"""Story props for "The Olympic Nap": road sign, start/finish banner, results board, playing cards."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); F = "/usr/share/fonts/truetype/dejavu/"
def font(sz, bold=True, serif=True): return ImageFont.truetype(F + ("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf") if serif else F + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)
def wood(w, h, seed, base=(120, 86, 52)):
    r = random.Random(seed); im = Image.new("RGB", (w, h), base); d = ImageDraw.Draw(im)
    for y in range(0, h, 3):
        c = r.randint(-18, 12); d.line((0, y, w, y + r.randint(-2, 2)), fill=(base[0] + c, base[1] + c, base[2] + c), width=2)
    return im.filter(ImageFilter.GaussianBlur(0.6))
def ctext(d, y, t, f, col, w):
    tw = d.textlength(t, font=f); d.text(((w - tw) / 2, y), t, font=f, fill=col)
# road sign
im = wood(900, 260, 1, (150, 112, 70)); d = ImageDraw.Draw(im)
ctext(d, 30, "ST. LOUIS", font(120), (245, 240, 225), 900); ctext(d, 165, "12 MILES  →", font(70), (245, 240, 225), 900)
d.rectangle((6, 6, 893, 253), outline=(60, 40, 22), width=10); im.save(os.path.join(T, "sign_stlouis.png"))
# banner (cloth)
im = Image.new("RGB", (2400, 360), (236, 230, 214)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 2400, 40), fill=(150, 25, 30)); d.rectangle((0, 320, 2400, 360), fill=(20, 45, 110))
ctext(d, 70, "OLYMPIC MARATHON", font(150), (25, 30, 60), 2400); ctext(d, 235, "ST. LOUIS  ·  AUGUST 30, 1904", font(64, False), (120, 25, 30), 2400)
im.save(os.path.join(T, "banner.png"))
# results board (chalkboard)
im = Image.new("RGB", (800, 1000), (28, 38, 32)); d = ImageDraw.Draw(im)
for _ in range(3000):
    x, y = random.randrange(800), random.randrange(1000); d.point((x, y), fill=(40, 52, 45))
d.rectangle((0, 0, 799, 999), outline=(110, 75, 40), width=30)
chalk = (232, 232, 222)
ctext(d, 60, "MARATHON", font(80, True, False), chalk, 800); ctext(d, 150, "RESULTS", font(60, False, False), chalk, 800)
rows = [("1.", "T. HICKS"), ("2.", "A. COREY"), ("3.", "A. NEWTON"), ("4.", "F. CARVAJAL")]
for i, (n, name) in enumerate(rows):
    y = 300 + i * 150; f = font(62 if i < 3 else 70, i == 3, False)
    d.text((80, y), n, font=f, fill=chalk if i < 3 else (250, 225, 120)); d.text((190, y), name, font=f, fill=chalk if i < 3 else (250, 225, 120))
d.ellipse((60, 735, 740, 870), outline=(250, 225, 120), width=6)
im = im.filter(ImageFilter.GaussianBlur(0.7)); im.save(os.path.join(T, "results_board.png"))
# playing cards (fanned hand texture + single card back)
im = Image.new("RGB", (250, 350), (245, 242, 232)); d = ImageDraw.Draw(im)
d.rectangle((4, 4, 245, 345), outline=(30, 30, 30), width=3); d.text((18, 12), "A", font=font(60, True, False), fill=(170, 20, 25))
d.text((90, 120), "♥", font=ImageFont.truetype(F + "DejaVuSans.ttf", 110), fill=(170, 20, 25)); im.save(os.path.join(T, "card_face.png"))
im = Image.new("RGB", (250, 350), (120, 20, 25)); d = ImageDraw.Draw(im)
for k in range(0, 600, 22): d.line((k, 0, k - 350, 350), fill=(160, 40, 45), width=5)
d.rectangle((8, 8, 241, 341), outline=(240, 230, 210), width=6); im.save(os.path.join(T, "card_back.png"))
print("props ok")
