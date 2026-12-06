"""Kapak (1080x1920) ve profil fotoğrafı (1080x1080) üretir.
Kullanım: python3 scripts/brand.py   → videolar/001-buyuk-ikramiye/kapak.jpg, assets/profil.png"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np

MAG = (255, 46, 160)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
f = ImageFont.truetype

kitchen = Image.open("assets/kitchen.png").convert("RGB")
K = ImageEnhance.Sharpness(kitchen.resize((kitchen.width*2, kitchen.height*2), Image.LANCZOS)).enhance(1.4)

def vignette(img, strength=0.6):
    W, H = img.size
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x-W/2)/(W*0.7))**2 + ((y-H/2)/(H*0.7))**2)
    m = np.clip(1.05 - r*strength, 0.35, 1)[..., None]
    return Image.fromarray(np.clip(np.asarray(img).astype(np.float32)*m, 0, 255).astype(np.uint8))

# ---------- KAPAK ----------
def cover(out, etiket="BÖLÜM 1", l1="100 MİLYON", l2="KAZANDIN", alt="Şimdi ne yapacaksın?", b1="SAKLA", b2="HARCA"):
    W, H = 1080, 1920
    # karakter alt yarıda, üst kısım başlık için koyu
    x0, x1, y0, y1 = 380*2, 1000*2, 100*2, 768*2
    ph = int(W*(y1-y0)/(x1-x0))
    pic = vignette(K.resize((W, ph), Image.BICUBIC, box=(x0, y0, x1, y1)), 0.45)
    img = Image.new("RGB", (W, H), (12, 8, 14))
    glow = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(glow).ellipse((-200, 150, W+200, 1000), fill=(120, 20, 80))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(160)), 0.6)
    top = H - ph
    m = Image.new("L", (W, ph), 255)
    for yy in range(220):
        ImageDraw.Draw(m).line((0, yy, W, yy), fill=int(255*yy/220))
    img.paste(pic, (0, top), m)
    d = ImageDraw.Draw(img)
    def center(y, txt, font, fill, stroke=0):
        bb = d.textbbox((0, 0), txt, font=font, stroke_width=stroke)
        d.text(((W-(bb[2]-bb[0]))/2-bb[0], y), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    # bölüm etiketi
    d.rounded_rectangle((W/2-150, 200, W/2+150, 256), 10, fill=MAG)
    center(208, etiket, f(MONO, 36), (255, 255, 255))
    center(280, l1, f(ANTON, 190), (255, 255, 255), 8)
    center(490, l2, f(ANTON, 190), MAG, 8)
    center(725, alt, f(INTER, 58), (255, 255, 255), 6)
    # alt seçim butonları
    d.rounded_rectangle((60, 1600, 520, 1730), 18, fill=(250, 248, 244))
    d.text((290, 1665), b1, font=f(INTER, 70), fill=(15, 15, 15), anchor="mm")
    d.rounded_rectangle((560, 1600, 1020, 1730), 18, fill=MAG)
    d.text((790, 1665), b2, font=f(INTER, 70), fill=(255, 255, 255), anchor="mm")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.save(out, quality=92)

# ---------- PROFİL ----------
def profile(out):
    S = 1080
    bg = Image.new("RGB", (S, S), (14, 10, 16))
    # pembe neon parıltı
    glow = Image.new("RGB", (S, S), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((90, 90, S-90, S-90), fill=MAG)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = Image.blend(bg, glow, 0.55)
    # karakter yüzü (mutfak görselinden)
    fx, fy, fs = K.width*0.475, K.height*0.37, K.height*0.62
    face = K.resize((860, 860), Image.LANCZOS, box=(fx-fs/2, fy-fs/2, fx+fs/2, fy+fs/2))
    mask = Image.new("L", (860, 860), 0); ImageDraw.Draw(mask).ellipse((0, 0, 859, 859), fill=255)
    bg.paste(face, (110, 110), mask)
    d = ImageDraw.Draw(bg)
    d.ellipse((100, 100, S-100, S-100), outline=MAG, width=20)
    bg.save(out)

if __name__ == "__main__":
    cover("videolar/001-buyuk-ikramiye/kapak.jpg")
    cover("videolar/002-kirmizi-araba/kapak.jpg", "BÖLÜM 2", "KAPIDA", "TEYZEN VAR", "Açacak mısın?", "AÇ", "AÇMA")
    profile("assets/profil.png")
    print("ok")
