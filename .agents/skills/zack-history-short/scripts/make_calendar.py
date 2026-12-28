# Two parchment wall calendars for October 1582:
#  tex/cal_before.png - the kid's calendar 1..31, days 1-3 crossed off, 10 circled (birthday)
#  tex/cal_after.png  - the real printed month: 4 is followed by 15, days 5-14 simply missing
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
W, H = 900, 1200
def base(seed):
    r = random.Random(seed); im = Image.new("RGB", (W, H), (226, 206, 160)); d = ImageDraw.Draw(im)
    for _ in range(9000):                                         # paper fibres / stains
        x, y = r.randrange(W), r.randrange(H); c = r.randint(-22, 10)
        d.point((x, y), (226 + c, 206 + c, 160 + c))
    for _ in range(30):
        x, y, s = r.randrange(W), r.randrange(H), r.randint(10, 45)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(218, 196, 150))
    im = im.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(120, 85, 45), width=18)
    return im, d
F = "C:/Windows/Fonts/"
title = ImageFont.truetype(F + "georgiab.ttf", 96); sub = ImageFont.truetype(F + "georgiab.ttf", 74)
day = ImageFont.truetype(F + "georgiab.ttf", 64); hd = ImageFont.truetype(F + "georgiab.ttf", 40)
INK = (40, 26, 16); RED = (175, 20, 15)
def header(d):
    d.text((W / 2, 110), "OCTOBER", font=title, fill=INK, anchor="mm")
    d.text((W / 2, 205), "1582", font=sub, fill=RED, anchor="mm")
    for i, n in enumerate("SMTWTFS"): d.text((90 + i * 120, 300), n, font=hd, fill=(110, 70, 40), anchor="mm")
    d.line((50, 330, W - 50, 330), fill=INK, width=4)
def cell(i):                                                     # i = grid index (0 = Sunday of week 1)
    return 90 + (i % 7) * 120, 410 + (i // 7) * 150
def cross(d, x, y):
    d.line((x - 42, y - 42, x + 42, y + 42), fill=RED, width=11); d.line((x - 42, y + 42, x + 42, y - 42), fill=RED, width=11)
# Oct 1 1582 was a Monday -> grid index 1
for LAST, NAME in ((3, "cal_before"), (4, "cal_before4")):
  im, d = base(3); header(d)
  for n in range(1, 32):
      x, y = cell(n); d.text((x, y), str(n), font=day, fill=INK, anchor="mm")
      if n <= LAST: cross(d, x, y)
      if n == 10:
          d.ellipse((x - 58, y - 52, x + 58, y + 52), outline=RED, width=9)
          d.text((x, y + 75), "MY DAY", font=ImageFont.truetype(F + "georgiab.ttf", 26), fill=RED, anchor="mm")
  im.save(f"tex/{NAME}.png")
im, d = base(5); header(d)
days = [1, 2, 3, 4] + list(range(15, 32))
for k, n in enumerate(days):
    x, y = cell(k + 1); d.text((x, y), str(n), font=day, fill=RED if n == 15 else INK, anchor="mm")
im.save("tex/cal_after.png"); print("ok")
