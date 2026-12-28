"""Story props drawn in PIL: diplomas, a sepia family photo, the journal cover, a tally sheet."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex"); F = "/usr/share/fonts/truetype/dejavu/"
def font(sz, bold=False, serif=True):
    for n in (("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf") if serif else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),):
        try: return ImageFont.truetype(F + n, sz)
        except Exception: pass
    return ImageFont.load_default()
def parchment(w, h, seed):
    r = random.Random(seed); im = Image.new("RGB", (w, h), (232, 220, 190)); d = ImageDraw.Draw(im)
    for _ in range(4000):
        x, y = r.randrange(w), r.randrange(h); c = r.randint(-18, 8)
        d.point((x, y), fill=(232 + c, 220 + c, 190 + c))
    return im.filter(ImageFilter.GaussianBlur(0.8))
def center(d, y, txt, f, col=(40, 28, 18), w=1000):
    tw = d.textlength(txt, font=f); d.text(((w - tw) / 2, y), txt, font=f, fill=col)
# diploma
im = parchment(1000, 760, 1); d = ImageDraw.Draw(im)
d.rectangle((30, 30, 970, 730), outline=(120, 90, 40), width=8); d.rectangle((50, 50, 950, 710), outline=(150, 115, 55), width=2)
center(d, 110, "SCHOOL OF MEDICINE", font(52, True)); center(d, 230, "This certifies that", font(36))
center(d, 300, "Donald L. Unger", font(70, True), (20, 20, 50)); center(d, 420, "has been awarded the degree of", font(34))
center(d, 480, "DOCTOR OF MEDICINE", font(60, True), (110, 20, 20))
d.ellipse((430, 570, 570, 700), fill=(150, 25, 25)); d.ellipse((450, 590, 550, 680), outline=(210, 160, 80), width=4)
im.save(os.path.join(T, "diploma.png"))
# second certificate
im = parchment(1000, 760, 2); d = ImageDraw.Draw(im)
d.rectangle((30, 30, 970, 730), outline=(40, 60, 100), width=8)
center(d, 140, "BOARD OF INTERNAL MEDICINE", font(46, True), (30, 40, 80)); center(d, 300, "Donald L. Unger, M.D.", font(64, True))
center(d, 430, "Certified Specialist", font(44)); im.save(os.path.join(T, "cert.png"))
# journal cover
im = Image.new("RGB", (700, 960), (238, 236, 228)); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 700, 170), fill=(120, 24, 30)); d.text((40, 40), "ARTHRITIS &", font=font(58, True, False), fill=(250, 245, 235))
d.text((40, 100), "RHEUMATISM", font=font(58, True, False), fill=(250, 245, 235))
d.text((40, 230), "Letters", font=font(40, True)); d.text((40, 300), "Does knuckle cracking", font=font(40))
d.text((40, 352), "lead to arthritis", font=font(40)); d.text((40, 404), "of the fingers?", font=font(40))
for i in range(14): d.line((40, 500 + i * 30, 660 - (i % 3) * 60, 500 + i * 30), fill=(150, 150, 150), width=6)
im.save(os.path.join(T, "journal.png"))
# sepia family photo (mother and boy, soft silhouettes)
im = Image.new("RGB", (600, 800), (150, 120, 85)); d = ImageDraw.Draw(im)
for y in range(800): d.line((0, y, 600, y), fill=(int(170 - y * 0.06), int(140 - y * 0.06), int(100 - y * 0.05)))
d.ellipse((150, 160, 290, 320), fill=(85, 62, 40)); d.rectangle((120, 300, 320, 800), fill=(70, 52, 34))
d.ellipse((350, 360, 450, 470), fill=(90, 66, 44)); d.rectangle((330, 460, 470, 800), fill=(78, 58, 38))
im = im.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 599, 799), outline=(235, 225, 205), width=26)
im.save(os.path.join(T, "photo.png"))
print("props ok")
