"""Serinin profil fotoğrafı: küçük yuvarlakta okunacak sade maskot ikonu (1080x1080).
Kullanım: python3 scripts/profil.py → assets/profil.png"""
from PIL import Image, ImageDraw, ImageFilter

S = 2160  # 2x çizip küçült (yumuşak kenar)
MAG = (255, 46, 160)
INK = (12, 10, 14)
CAP = (28, 32, 48)
HOOD = (34, 32, 36)

img = Image.new("RGB", (S, S), (24, 8, 22))
glow = Image.new("RGB", (S, S), (0, 0, 0))
ImageDraw.Draw(glow).ellipse((200, 120, S-200, S-280), fill=MAG)
img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(260)), 0.85)
d = ImageDraw.Draw(img)
OL = 34  # çizgi kalınlığı

# kapüşonlu omuzlar
d.rounded_rectangle((380, 1720, 1780, 2600), 420, fill=HOOD, outline=INK, width=OL)
d.line((1080, 1760, 1080, 2160), fill=(20, 18, 22), width=18)
d.line((960, 1800, 930, 2060), fill=(200, 200, 200), width=14)
d.line((1200, 1800, 1230, 2060), fill=(200, 200, 200), width=14)

# kafa
hx, hy, r = 1080, 1170, 600
d.ellipse((hx-r, hy-r, hx+r, hy+r), fill=(244, 242, 240), outline=INK, width=OL)
# yanak gölgesi
sh = Image.new("L", (S, S), 0)
ImageDraw.Draw(sh).ellipse((hx-r+40, hy-r+40, hx+r-40, hy+r-40), fill=255)
cut = Image.new("L", (S, S), 0)
ImageDraw.Draw(cut).ellipse((hx-r-160, hy-r-120, hx+r-170, hy+r-150), fill=255)
from PIL import ImageChops
shade = ImageChops.subtract(sh, cut).filter(ImageFilter.GaussianBlur(30))
img.paste(Image.new("RGB", (S, S), (205, 200, 210)), (0, 0), shade.point(lambda v: int(v*0.55)))
d = ImageDraw.Draw(img)

# şapka kubbesi
d.chord((hx-r-10, hy-r-150, hx+r+10, hy+r-260), 180, 360, fill=CAP, outline=INK, width=OL)
d.ellipse((hx-55, hy-r-185, hx+55, hy-r-95), fill=CAP, outline=INK, width=OL)
d.line((hx-r+20, hy-230+20, hx+r-20, hy-230+20), fill=INK, width=OL)  # alt kenar
# siper (sola doğru)
d.polygon([(hx-r-10, hy-210), (hx-r-330, hy-150), (hx-r-300, hy-80), (hx-120, hy-150)], fill=CAP)
d.line([(hx-r-10, hy-210), (hx-r-330, hy-150), (hx-r-300, hy-80), (hx-120, hy-150)], fill=INK, width=OL, joint="curve")
# şapka parlaması
d.arc((hx-r+120, hy-r-60, hx+r-120, hy+r-300), 200, 250, fill=(80, 90, 120), width=26)

# gözler
for ex in (hx-180, hx+170):
    d.ellipse((ex-48, hy+40, ex+48, hy+160), fill=INK)
    d.ellipse((ex-18, hy+62, ex+6, hy+90), fill=(255, 255, 255))
# kaşlar: biri kalkık (merak / "sonra ne olacak?")
d.arc((hx-300, hy-80, hx-60, hy+80), 200, 330, fill=INK, width=30)
d.line((hx+60, hy-10, hx+290, hy+20), fill=INK, width=30)
# ağız: küçük yan gülümseme
d.arc((hx-60, hy+210, hx+160, hy+330), 20, 150, fill=INK, width=26)

# dış halka
d.ellipse((40, 40, S-40, S-40), outline=MAG, width=0)

img = img.crop((150, 110, S-150, S-190)).resize((1080, 1080), Image.LANCZOS)
img.save("assets/profil.png")
print("ok")
