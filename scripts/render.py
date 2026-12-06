import subprocess, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np

W, H, FPS = 1080, 1920, 30
DUR = 35.2
MAG = (255, 46, 160)
CREAM = (242, 236, 224)

F_CAP = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def font(p, s): return ImageFont.truetype(p, s)

kitchen = Image.open("assets/kitchen.png").convert("RGB")
kitchen = ImageEnhance.Sharpness(kitchen.resize((kitchen.width*2, kitchen.height*2), Image.LANCZOS)).enhance(1.4)
street = Image.open("assets/street.png").convert("RGB")
street = ImageEnhance.Sharpness(street.resize((street.width*2, street.height*2), Image.LANCZOS)).enhance(1.3)

def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def back(x):
    x = max(0, min(1, x)); c = 1.70158
    return 1 + (c+1)*(x-1)**3 + c*(x-1)**2

def kb(src, cx, cy, h0, h1, t, dx=0, dy=0):
    """crop 9:16 window of height h (src px) centred at cx,cy (fractions)"""
    h = h0 + (h1-h0)*ease(t)
    w = h*9/16
    x = cx*src.width - w/2 + dx*t*src.width
    y = cy*src.height - h/2 + dy*t*src.height
    x = max(0, min(src.width-w, x)); y = max(0, min(src.height-h, y))
    return src.resize((W, H), Image.BICUBIC, box=(x, y, x+w, y+h))

def text_center(d, y, txt, f, fill=(255,255,255), stroke=0, sfill=(0,0,0)):
    bb = d.textbbox((0,0), txt, font=f, stroke_width=stroke)
    x = (W-(bb[2]-bb[0]))/2 - bb[0]
    d.text((x, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return bb[3]-bb[1]

CAPS = [
 (0.0,2.7,"Az önce piyangodan|yüz milyon lira kazandın."),
 (2.9,5.95,"Bilet şu an titreyen|ellerinin arasında."),
 (6.1,7.95,"Peki asıl zor kısmı ne?"),
 (8.0,9.3,"DAHA YENİ BAŞLIYOR."),
 (9.4,10.45,"BİRİNCİ SORUN"),
 (10.5,11.95,"Bu haber yayılacak."),
 (12.0,16.25,"Teyzen, kuzenlerin, on yıldır|görmediğin akrabalar..."),
 (16.35,19.3,"Bir haftada telefonun|yüzlerce kez çalacak."),
 (24.5,27.8,"Ama bu gece bir vitrinin|önünden geçiyorsun."),
 (27.95,30.1,"Şimdi iki seçeneğin var."),
 (30.25,34.2,"Hikâye sizin seçiminize|göre şekillenecek."),
]
capf = font(F_CAP, 60)
def draw_caption(img, t, y=1440):
    for s, e, txt in CAPS:
        if s <= t < e:
            d = ImageDraw.Draw(img)
            p = ease((t-s)/0.12)
            lines = txt.split("|")
            yy = y + (1-p)*18
            for ln in lines:
                h = text_center(d, yy, ln, capf, stroke=7)
                yy += 80
            return

hudl = font(F_MONO, 22); hudv = font(F_CAP, 40)
# HUD Instagram'ın üst arayüzünün (başlık, kamera simgesi) altında kalsın: güvenli bölge y>=300, kenarlar 60 px
HUD_Y = 320
def draw_hud(img, arayan, dikkat, gun="1. GÜN"):
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    y0 = HUD_Y
    boxes = [("NAKİT", "₺100.000.000", 60, 420), ("ARAYAN", f"{arayan}", 500, 250), ("DİKKAT", f"%{dikkat}", 770, 250)]
    for lab, val, x, w in boxes:
        d.rounded_rectangle((x, y0, x+w, y0+104), 16, fill=(10,10,14,210))
        d.text((x+20, y0+12), lab, font=hudl, fill=(200,200,200,255))
        col = (255,255,255,255) if lab != "DİKKAT" or dikkat == 0 else MAG+(255,)
        d.text((x+20, y0+42), val, font=hudv, fill=col)
        if lab == "DİKKAT":
            d.rectangle((x+20, y0+92, x+w-20, y0+96), fill=(60,60,60,255))
            d.rectangle((x+20, y0+92, x+20+(w-40)*dikkat/100, y0+96), fill=MAG+(255,))
    d.rounded_rectangle((60, y0+120, 188, y0+164), 8, fill=MAG+(255,))
    d.text((78, y0+128), gun, font=font(F_MONO, 24), fill=(255,255,255,255))
    img.paste(ov, (0,0), ov)

def vignette():
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x-W/2)/(W*0.75))**2 + ((y-H/2)/(H*0.7))**2)
    return np.clip(1.05 - r*0.55, 0.45, 1)[..., None]
VIG = vignette()
def grade(img, dark=1.0):
    a = np.asarray(img).astype(np.float32) * VIG * dark
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---- scene renderers ----
def scene_A(t, lt, L):  # kitchen wide
    img = kb(kitchen, 0.52, 0.50, kitchen.height*1.0, kitchen.height*0.86, lt/L)
    img = grade(img); draw_hud(img, 0, 0); return img

def scene_B(t, lt, L):  # face close-up
    shake = 0
    if t > 8.0: shake = math.sin(t*90)*6*max(0, 1-(t-8.0)/0.4)
    img = kb(kitchen, 0.50, 0.42, kitchen.height*0.62, kitchen.height*0.50, lt/L)
    if shake: img = img.transform(img.size, Image.AFFINE, (1,0,shake,0,1,0))
    img = grade(img); draw_hud(img, 0, 0); return img

titf = font(F_ANTON, 210); smallmono = font(F_MONO, 30)
def scene_C(t, lt, L):  # title card
    img = kb(street, 0.5, 0.5, street.height*0.98, street.height*0.88, lt/L)
    img = grade(img, 0.62)
    d = ImageDraw.Draw(img)
    text_center(d, 560, "B Ö L Ü M  1  —  B Ü Y Ü K  İ K R A M İ Y E", smallmono, fill=(235,235,235))
    lines = [("HERKES", (255,255,255)), ("SENİ", (255,255,255)), ("ARAYACAK", MAG)]
    for i, (ln, c) in enumerate(lines):
        p = back((lt - 0.12*i)/0.35)
        if p <= 0.001: continue
        layer = Image.new("RGBA", (W, 260), (0,0,0,0))
        ImageDraw.Draw(layer).text((W/2, 130), ln, font=titf, fill=c+(255,), anchor="mm", stroke_width=6, stroke_fill=(0,0,0,255))
        s = 0.6 + 0.4*p
        lw, lh = int(W*s), int(260*s)
        layer = layer.resize((lw, lh), Image.BICUBIC)
        img.paste(layer, ((W-lw)//2, int(640 + i*215 + (260-lh)/2)), layer)
    return img

def person(d, x, y, s, col):
    d.ellipse((x+s*0.28, y, x+s*0.72, y+s*0.44), fill=col)
    d.rounded_rectangle((x+s*0.12, y+s*0.5, x+s*0.88, y+s), int(s*0.25), fill=col)

monof = font(F_MONO, 30); bigf = font(F_CAP, 150); labf = font(F_CAP, 54)
def scene_D(t, lt, L):  # cream infographic
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    text_center(d, 220, "S O R U N  1  ·  A K R A B A L A R", monof, fill=(60,60,60))
    cols, rows, s, gap = 10, 10, 74, 18
    gx = (W - (cols*s + (cols-1)*gap))//2; gy = 320
    n = int(cols*rows*2.2 * ease((lt-0.2)/3.8))
    for i in range(cols*rows):
        r, c = divmod(i, cols)
        col = MAG if i < n else (220,212,198)
        if i < n and i == n-1: col = (30,30,30)
        person(d, gx + c*(s+gap), gy + r*(s+gap), s, col)
    # counter
    if t >= 16.3:
        p = ease((t-16.3)/2.6)
        val = int(247*p)
        text_center(d, 1285, "CEVAPSIZ ARAMA", monof, fill=(60,60,60))
        text_center(d, 1315, f"{val}", bigf, fill=MAG)
    else:
        text_center(d, 1300, f"{min(n,100)}+ akraba" if n>=100 else f"{n} akraba", labf, fill=(25,25,25))
    return img

kuralf = font(F_CAP, 76); kural_lab = font(F_MONO, 34)
KW = [("İkramiyeyi",20.7),("çekene",21.4),("kadar",21.78),("kimseye",22.5),("tek",23.05),("kelime",23.3),("etme.",23.68)]
def scene_E(t, lt, L):  # black rule card
    img = Image.new("RGB", (W, H), (14,12,14)); d = ImageDraw.Draw(img)
    text_center(d, 770, "K U R A L  1", kural_lab, fill=MAG)
    shown = [w for w, s in KW if t >= s - 0.05]
    l1 = " ".join(shown[:3]); l2 = " ".join(shown[3:])
    if l1: text_center(d, 840, l1, kuralf)
    if l2: text_center(d, 940, l2, kuralf)
    return img

def scene_F(t, lt, L):  # street tilt-up
    img = kb(street, 0.5, 0.62, street.height*0.86, street.height*0.80, lt/L, dy=-0.12)
    img = grade(img, 0.95)
    p = ease(lt/L)
    draw_hud(img, int(247*min(1, p*1.5)), int(35*p), "2. GÜN"); return img

btnf = font(F_CAP, 74); pillf = font(F_MONO, 26)
def scene_G(t, lt, L):  # choice
    img = kb(kitchen, 0.50, 0.40, kitchen.height*0.55, kitchen.height*0.47, lt/L)
    img = grade(img, 0.8); draw_hud(img, 247, 35, "2. GÜN")
    p = back((lt-0.35)/0.45)
    if p > 0.001:
        ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
        oy = (1-p)*260
        d.rounded_rectangle((280, 1570+oy, 800, 1618+oy), 10, fill=(15,15,15,230))
        d.text((W/2, 1594+oy), "YORUMLARA TEK KELİME YAZ", font=pillf, fill=(255,255,255,255), anchor="mm")
        d.rounded_rectangle((40, 1640+oy, 525, 1780+oy), 18, fill=(250,248,244,255))
        d.text((282, 1710+oy), "SAKLA", font=btnf, fill=(15,15,15,255), anchor="mm")
        d.rounded_rectangle((555, 1640+oy, 1040, 1780+oy), 18, fill=MAG+(255,))
        d.text((797, 1710+oy), "HARCA", font=btnf, fill=(255,255,255,255), anchor="mm")
        # pulse
        if lt > 2.5:
            k = (math.sin(lt*5)+1)/2
            d.rounded_rectangle((555-6*k, 1640-6*k+oy, 1040+6*k, 1780+6*k+oy), 22, outline=MAG+(int(160*k),), width=5)
        img.paste(ov, (0,0), ov)
    return img

SCENES = [(0.0,6.1,scene_A),(6.1,9.35,scene_B),(9.35,12.0,scene_C),(12.0,19.5,scene_D),
          (19.5,24.45,scene_E),(24.45,27.9,scene_F),(27.9,DUR,scene_G)]
CAPY = {scene_D: 1580, scene_G: 1190}

def frame(t):
    for s, e, fn in SCENES:
        if s <= t < e:
            lt = t - s
            img = fn(t, lt, e - s)
            # cut punch-in
            if lt < 0.2:
                k = 1 + 0.05*(1-ease(lt/0.2))
                cw, ch = W/k, H/k
                img = img.resize((W, H), Image.BICUBIC, box=((W-cw)/2, (H-ch)/2, (W+cw)/2, (H+ch)/2))
            if fn is not scene_E:
                draw_caption(img, t, CAPY.get(fn, 1440))
            return img
    return Image.new("RGB", (W, H))

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]:
            frame(float(tt)).save(f"output/test_{tt}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
                          "-i","-","-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","output/video.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)):
        p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
