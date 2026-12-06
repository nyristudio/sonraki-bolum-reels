"""Bölüm 2 — Kırmızı Araba (HARCA seçimi). render.py'deki yardımcıları kullanır.
python3 scripts/bolum02.py            → output/video02.mp4 (sessiz)
python3 scripts/bolum02.py 5 18       → test kareleri"""
import math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import render as r
from PIL import Image, ImageDraw

W, H, FPS, MAG, CREAM = r.W, r.H, r.FPS, r.MAG, r.CREAM
DUR = 34.0
font, ease, back, kb, grade = r.font, r.ease, r.back, r.kb, r.grade
tc = r.text_center

r.CAPS[:] = [
 (0.0, 2.25, "Seçimini yaptın:|harcıyorsun."),
 (2.4, 5.95, "Ertesi sabah, o kırmızı|arabanın anahtarı cebinde."),
 (6.1, 7.5, "Ama bir sorun var."),
 (7.65, 9.6, "İkramiyeyi daha|çekmedin bile."),
 (9.75, 12.1, "Kapora için bütün|birikimini verdin."),
 (12.25, 13.5, "İKİNCİ SORUN"),
 (13.6, 16.55, "Araba sokağa girdiği an,|herkes gördü."),
 (16.65, 19.6, "Bakkal, komşular,|apartman yöneticisi..."),
 (19.65, 21.7, "Bir saatte bütün|mahalle biliyor."),
 (26.4, 28.75, "Ve şimdi... kapı çalıyor."),
 (28.9, 30.7, "Kapının önünde|teyzen var."),
 (30.8, 33.6, "Açacak mısın?"),
]
KNOCKS = [27.75, 28.0, 28.25, 29.9, 30.15]

hudl, hudv = font(r.F_MONO, 22), font(r.F_CAP, 40)
def hud(img, nakit, arayan, dikkat, gun="3. GÜN", nakit_red=False):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); y0 = r.HUD_Y
    for lab, val, x, w in [("NAKİT", nakit, 60, 420), ("ARAYAN", f"{arayan}", 500, 250), ("DİKKAT", f"%{dikkat}", 770, 250)]:
        d.rounded_rectangle((x, y0, x+w, y0+104), 16, fill=(10, 10, 14, 210))
        d.text((x+20, y0+12), lab, font=hudl, fill=(200, 200, 200, 255))
        red = (lab == "DİKKAT" and dikkat > 0) or (lab == "NAKİT" and nakit_red)
        d.text((x+20, y0+42), val, font=hudv, fill=MAG+(255,) if red else (255, 255, 255, 255))
        if lab == "DİKKAT":
            d.rectangle((x+20, y0+92, x+w-20, y0+96), fill=(60, 60, 60, 255))
            d.rectangle((x+20, y0+92, x+20+(w-40)*dikkat/100, y0+96), fill=MAG+(255,))
    d.rounded_rectangle((60, y0+120, 188, y0+164), 8, fill=MAG+(255,))
    d.text((78, y0+128), gun, font=font(r.F_MONO, 24), fill=(255, 255, 255, 255))
    img.paste(ov, (0, 0), ov)

def key_fob(img, cx, cy, s, ang):
    lay = Image.new("RGBA", (500, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse((190, 20, 310, 140), outline=(220, 220, 225, 255), width=18)          # halka
    d.rounded_rectangle((150, 120, 350, 420), 70, fill=(210, 20, 40, 255), outline=(10, 10, 12, 255), width=14)
    for i, yy in enumerate((200, 280)):
        d.rounded_rectangle((200, yy, 300, yy+55), 18, fill=(30, 30, 34, 255))
    d.polygon([(232, 213), (268, 213), (250, 240)], fill=(220, 220, 225, 255))
    d.polygon([(232, 322), (268, 322), (250, 295)], fill=(220, 220, 225, 255))
    lay = lay.rotate(ang, Image.BICUBIC).resize((int(500*s), int(500*s)), Image.BICUBIC)
    img.paste(lay, (int(cx-250*s), int(cy-250*s)), lay)

titf = font(r.F_ANTON, 230); mono = font(r.F_MONO, 30)
def s_title(t, lt, L):
    img = grade(kb(r.street, 0.5, 0.5, r.street.height*0.98, r.street.height*0.9, lt/L), 0.6)
    d = ImageDraw.Draw(img)
    tc(d, 600, "B Ö L Ü M  2  —  S E Ç İ M :  H A R C A", mono, fill=(235, 235, 235))
    for i, (ln, c) in enumerate([("KIRMIZI", (255, 255, 255)), ("ARABA", MAG)]):
        p = back((lt-0.12*i)/0.35)
        if p <= 0.001: continue
        lay = Image.new("RGBA", (W, 280), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W/2, 140), ln, font=titf, fill=c+(255,), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
        s = 0.6+0.4*p; lw, lh = int(W*s), int(280*s)
        img.paste(lay.resize((lw, lh)), ((W-lw)//2, int(680+i*250+(280-lh)/2)), lay.resize((lw, lh)))
    return img

def s_key(t, lt, L):
    img = grade(kb(r.street, 0.5, 0.66, r.street.height*0.84, r.street.height*0.76, lt/L, dy=-0.06), 0.85)
    hud(img, "₺100.000.000", 247, 40)
    p = back((lt-0.9)/0.45)
    if p > 0.001: key_fob(img, W/2, 980, 0.9*p, 12*math.sin(lt*3))
    return img

big = font(r.F_CAP, 64); lab = font(r.F_MONO, 30)
def s_money(t, lt, L):
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    tc(d, 330, "S O R U N  1 ½  ·  P A R A", mono, fill=(60, 60, 60))
    # ikramiye kutusu
    d.rounded_rectangle((90, 440, 990, 720), 24, fill=(255, 255, 255), outline=(25, 25, 25), width=6)
    d.text((130, 470), "İKRAMİYE", font=lab, fill=(80, 80, 80))
    d.text((130, 520), "₺100.000.000", font=font(r.F_CAP, 96), fill=(25, 25, 25))
    if t >= 8.4:  # damga
        p = back((t-8.4)/0.3)
        st = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((8, 8, 552, 142), 18, outline=MAG+(255,), width=12)
        sd.text((280, 75), "ÇEKİLMEDİ", font=font(r.F_ANTON, 100), fill=MAG+(255,), anchor="mm")
        st = st.rotate(-8, Image.BICUBIC, expand=True); s = (1.8-0.8*p)*0.7
        st = st.resize((int(st.width*s), int(st.height*s)))
        img.paste(st, (int(W-110-st.width), int(760-st.height/2)), st)
    # birikim barı
    d.text((90, 880), "BİRİKİMİN", font=lab, fill=(80, 80, 80))
    frac = 1 - ease((t-9.9)/1.8)
    d.rounded_rectangle((90, 930, 990, 1020), 20, fill=(222, 214, 200))
    if frac > 0.01: d.rounded_rectangle((90, 930, 90+900*frac, 1020), 20, fill=(25, 25, 25))
    tc(d, 1045, f"₺{int(85000*frac):,}".replace(",", "."), big, fill=MAG if frac < 0.02 else (25, 25, 25))
    if t >= 11.0:
        tc(d, 1145, "→ KAPORA", lab, fill=(60, 60, 60))
    return img

def s_face(t, lt, L):
    sh = math.sin(t*90)*7*max(0, 1-lt/0.45)
    img = kb(r.kitchen, 0.5, 0.42, r.kitchen.height*0.6, r.kitchen.height*0.52, lt/L)
    img = img.transform(img.size, Image.AFFINE, (1, 0, sh, 0, 1, 0))
    img = grade(img); hud(img, "₺0", 312, 55, nakit_red=True); return img

def house(d, x, y, s, col):
    d.polygon([(x, y+s*0.45), (x+s/2, y), (x+s, y+s*0.45)], fill=col)
    d.rectangle((x+s*0.12, y+s*0.45, x+s*0.88, y+s), fill=col)
    d.rectangle((x+s*0.4, y+s*0.65, x+s*0.6, y+s), fill=CREAM)

cnt = font(r.F_CAP, 150)
def s_hood(t, lt, L):
    img = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(img)
    tc(d, 330, "S O R U N  2  ·  M A H A L L E", mono, fill=(60, 60, 60))
    cols, rows, s, gap = 8, 6, 92, 22
    gx = (W-(cols*s+(cols-1)*gap))//2; gy = 420
    n = int(cols*rows*ease((t-15.4)/5.6))
    for i in range(cols*rows):
        rr, c = divmod(i, cols)
        house(d, gx+c*(s+gap), gy+rr*(s+gap), s, MAG if i < n else (222, 214, 200))
    tc(d, 1150, "SENİ KONUŞAN", mono, fill=(60, 60, 60))
    tc(d, 1185, f"{int(1240*ease((t-15.4)/5.6))}", cnt, fill=MAG)
    return img

kf = font(r.F_CAP, 76)
KW = [("Para", 23.05), ("hesabına", 23.33), ("geçmeden,", 23.83), ("tek", 24.75), ("kuruş", 25.02), ("harcama.", 25.33)]
def s_rule(t, lt, L):
    img = Image.new("RGB", (W, H), (14, 12, 14)); d = ImageDraw.Draw(img)
    tc(d, 770, "K U R A L  2", font(r.F_MONO, 34), fill=MAG)
    shown = [w for w, s0 in KW if t >= s0-0.05]
    if shown[:3]: tc(d, 840, " ".join(shown[:3]), kf)
    if shown[3:]: tc(d, 940, " ".join(shown[3:]), kf)
    return img

btn = font(r.F_CAP, 74); pill = font(r.F_MONO, 26)
def s_door(t, lt, L):
    knock = sum(math.exp(-(t-k)*25)*(t >= k) for k in KNOCKS)
    img = kb(r.kitchen, 0.5, 0.40, r.kitchen.height*0.55, r.kitchen.height*0.47, lt/L)
    z = 1+0.025*min(1, knock)
    if knock > 0.02:
        cw, ch = W/z, H/z
        img = img.resize((W, H), Image.BICUBIC, box=((W-cw)/2, (H-ch)/2, (W+cw)/2, (H+ch)/2))
    img = grade(img, 0.8); hud(img, "₺0", 312, 80, nakit_red=True)
    d = ImageDraw.Draw(img)
    if any(k <= t < k+0.35 for k in KNOCKS):
        d.text((W-120, 760), "TAK!", font=font(r.F_ANTON, 90), fill=(255, 255, 255), anchor="rm", stroke_width=6, stroke_fill=(0, 0, 0))
    p = back((t-30.85)/0.45)
    if p > 0.001:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov); oy = (1-p)*260
        o.rounded_rectangle((280, 1570+oy, 800, 1618+oy), 10, fill=(15, 15, 15, 230))
        o.text((W/2, 1594+oy), "YORUMLARA TEK KELİME YAZ", font=pill, fill=(255, 255, 255, 255), anchor="mm")
        o.rounded_rectangle((60, 1640+oy, 525, 1780+oy), 18, fill=(250, 248, 244, 255))
        o.text((292, 1710+oy), "AÇ", font=btn, fill=(15, 15, 15, 255), anchor="mm")
        o.rounded_rectangle((555, 1640+oy, 1020, 1780+oy), 18, fill=MAG+(255,))
        o.text((787, 1710+oy), "AÇMA", font=btn, fill=(255, 255, 255, 255), anchor="mm")
        if t > 32:
            k = (math.sin(t*5)+1)/2
            o.rounded_rectangle((555-6*k, 1634-6*k+oy, 1020+6*k, 1786+6*k+oy), 22, outline=MAG+(int(160*k),), width=5)
        img.paste(ov, (0, 0), ov)
    return img

SCENES = [(0.0, 2.35, s_title), (2.35, 6.05, s_key), (6.05, 12.2, s_money), (12.2, 13.55, s_face),
          (13.55, 21.8, s_hood), (21.8, 26.35, s_rule), (26.35, DUR, s_door)]
CAPY = {s_money: 1580, s_hood: 1580, s_door: 1190}
CUTS = [s for s, _, _ in SCENES[1:]]

def frame(t):
    for s, e, fn in SCENES:
        if s <= t < e:
            lt = t-s; img = fn(t, lt, e-s)
            if lt < 0.2:
                k = 1+0.05*(1-ease(lt/0.2)); cw, ch = W/k, H/k
                img = img.resize((W, H), Image.BICUBIC, box=((W-cw)/2, (H-ch)/2, (W+cw)/2, (H+ch)/2))
            if fn is not s_rule: r.draw_caption(img, t, CAPY.get(fn, 1440))
            return img

if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    if len(sys.argv) > 1:
        for tt in sys.argv[1:]: frame(float(tt)).save(f"output/test02_{tt}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "output/video02.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
    print("cuts:", CUTS, "knocks:", KNOCKS)
