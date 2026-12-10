#!/usr/bin/env python3
"""aciklama_kontrol.py - Reels açıklamasını (aciklama.txt) denetler ve yüklemeden önce temizler.

instagram-agent-skill'in caption linter'ı (ig-caption/caption.py) ile humanizer'ının
dile bağlı olmayan kısmından (ig-human/humanize.py) Türkçeye uyarlandı.

İki iş yapar:
  1. DENETİM  (elle, paketleme adımında):  python3 araclar/aciklama_kontrol.py videolar/<bölüm>
     Akışta görünen ilk ~125 karakteri kutu içinde gösterir; etiket sayısı, ilk satır, link,
     yorum sorusu, görünmez karakter ve em dash kontrollerini yapar. FAIL varsa çıkış kodu 1.
  2. TEMİZLİK (otomatik, instagram_yukle.py yüklemeden hemen önce çağırır):  temizle(metin)
     - Görünmez karakterleri siler (sıfır genişlikli boşluk, BOM, yumuşak tire, etiket karakterleri...).
     - Em dash'i virgüle çevirir.
     - Instagram'ın 18 Aralık 2025'ten beri uyguladığı 5 etiket sınırına indirir: önce genel
       etiketleri (#keşfet, #reels, #viral...) atar, hesabın kendi etiketini ve konu etiketlerini tutar.
     Dosyanın kendisi değişmez; yalnızca Instagram'a giden metin temizlenir.

Kullanım
  python3 araclar/aciklama_kontrol.py videolar/040-ornek          # tek bölüm
  python3 araclar/aciklama_kontrol.py videolar/*                  # hepsi (özet)
  python3 araclar/aciklama_kontrol.py videolar/040-ornek --temiz  # Instagram'a gidecek hâli yazdır
"""
import os
import re
import sys
import textwrap
import unicodedata

SINIR = 2200          # Instagram açıklama sınırı
KESIM = 125           # akışta "... devamı" öncesi görünen yaklaşık karakter
ETIKET_SINIRI = 5     # 18.12.2025'ten beri gönderi/Reels başına en fazla 5 etiket

ETIKET_RE = re.compile(r"(?<![\w#])#[^\s#.,!?;:()\[\]\"']+", re.UNICODE)
LINK_RE = re.compile(r"https?://\S+|\bwww\.\S+", re.IGNORECASE)

# Hiçbir şeyi tarif etmeyen, sınırdaki yeri boşa harcayan etiketler (küçük harfle).
GENEL = {
    "#keşfet", "#kesfet", "#keşfetteyiz", "#keşfetbeniöneçıkar", "#kesfetbeniönecikar",
    "#explore", "#explorepage", "#reels", "#reel", "#reelsinstagram", "#instareels",
    "#viral", "#viralreels", "#viralvideo", "#fyp", "#foryou", "#foryoupage", "#trend",
    "#trending", "#instagood", "#instagram", "#takip", "#beğeni", "#like4like", "#follow",
    "#video", "#komikvideo", "#komikvideolar", "#mizah", "#komik",
}
# Bu hesapların kendi adı / seri etiketi her zaman korunur.
MARKA = {"#cizgikesitai", "#dumanlikent", "#dumanlikentai", "#cizgiseltarihai",
         "#küfürlütarih", "#kufurlutarih", "#karabük"}

GORUNMEZ_BOSLUK = "      "


def _kucuk(t):
    return t.replace("I", "ı").replace("İ", "i").lower()


def etiketler(metin):
    return ETIKET_RE.findall(metin)


def etiket_kirp(metin, sinir=ETIKET_SINIRI):
    """Etiketleri en fazla `sinir` taneye indirir. Döner: (metin, atılanlar)."""
    hepsi = etiketler(metin)
    if len(hepsi) <= sinir:
        return metin, []
    gorulen, tekil = set(), []
    for t in hepsi:                          # aynı etiket iki kez yazılmışsa biri yeter
        if _kucuk(t) not in gorulen:
            gorulen.add(_kucuk(t)); tekil.append(t)

    def oncelik(t):
        k = _kucuk(t)
        return 0 if k in MARKA else (2 if k in GENEL else 1)

    sirali = sorted(range(len(tekil)), key=lambda i: (oncelik(tekil[i]), i))
    tut = {_kucuk(tekil[i]) for i in sirali[:sinir]}
    atilan, kalan_kez = [], set()

    def degistir(m):
        k = _kucuk(m.group(0))
        if k in tut and k not in kalan_kez:
            kalan_kez.add(k); return m.group(0)
        atilan.append(m.group(0)); return ""

    yeni = ETIKET_RE.sub(degistir, metin)
    yeni = re.sub(r"[ \t]{2,}", " ", yeni)
    yeni = re.sub(r"(?m)[ \t]+$", "", yeni)
    yeni = re.sub(r"(?m)^[ \t]+(?=#)", "", yeni)
    yeni = re.sub(r"\n{3,}", "\n\n", yeni).strip()
    return yeni, atilan


def _emoji_mi(c):
    return ord(c) >= 0x2600 and unicodedata.category(c) in ("So", "Sk", "Mn")


def _gorunmez_mi(metin, i):
    """Cf karakteri; ama emoji dizilerini birleştiren ZWJ (👨‍👩‍👧 gibi) dokunulmaz."""
    c = metin[i]
    if unicodedata.category(c) != "Cf":
        return False
    if c == "‍" and 0 < i < len(metin) - 1 and _emoji_mi(metin[i - 1]) and _emoji_mi(metin[i + 1]):
        return False
    return True


def _cf_sil(metin):
    return "".join(c for i, c in enumerate(metin) if not _gorunmez_mi(metin, i))


def gorunmez_say(metin):
    return sum(1 for i in range(len(metin)) if _gorunmez_mi(metin, i)) + \
        sum(metin.count(c) for c in GORUNMEZ_BOSLUK)


def temizle(metin):
    """Instagram'a gidecek hâl. Döner: (temiz_metin, notlar)."""
    notlar = []
    n = gorunmez_say(metin)
    if n:
        for c in GORUNMEZ_BOSLUK:
            metin = metin.replace(c, " ")
        metin = _cf_sil(metin)
        notlar.append(f"{n} görünmez karakter temizlendi")
    if "—" in metin:
        k = metin.count("—")
        metin = re.sub(r"\s*—\s*", ", ", metin)
        metin = re.sub(r",\s*([,.;:!?])", r"\1", metin)
        notlar.append(f"{k} em dash virgüle çevrildi")
    metin, atilan = etiket_kirp(metin)
    if atilan:
        notlar.append(f"etiket {ETIKET_SINIRI}'e indirildi, atılan: {' '.join(atilan)}")
    return metin.strip(), notlar


def denetle(metin):
    """Döner: [(durum, kontrol, ayrıntı), ...]"""
    s = []
    duz = metin.strip()
    satirlar = [l for l in duz.split("\n")]
    ilk = satirlar[0].strip() if satirlar else ""
    pencere = duz[:KESIM]
    ets = etiketler(duz)

    s.append(("FAIL" if len(duz) > SINIR else "PASS", "UZUNLUK", f"{len(duz)} / {SINIR} karakter"))

    if not ilk:
        s.append(("FAIL", "İLK SATIR", "boş satırla başlıyor"))
    elif ilk.startswith(("#", "@")):
        s.append(("FAIL", "İLK SATIR", "etiket ya da @ ile başlıyor; ilk satır kanca cümlesi olmalı"))
    elif len(ilk) > KESIM:
        s.append(("WARN", "İLK SATIR", f"{len(ilk)} karakter; akışta {KESIM}'te yarım kesilir"))
    else:
        s.append(("PASS", "İLK SATIR", f"{len(ilk)} karakter, tamamı görünüyor"))

    genel = [t for t in ets if _kucuk(t) in GENEL]
    if len(ets) > ETIKET_SINIRI:
        s.append(("FAIL", "ETİKET", f"{len(ets)} etiket; Instagram en fazla {ETIKET_SINIRI} sayıyor "
                                    "(yükleyici fazlasını atar ama baştan 3-5 konu etiketi yaz)"))
    elif genel:
        s.append(("WARN", "ETİKET", f"{len(ets)} etiket, {len(genel)} tanesi genel ({' '.join(genel[:3])}); "
                                    "bunlar hiçbir şey anlatmıyor"))
    else:
        s.append(("PASS", "ETİKET", f"{len(ets)} etiket"))

    if any(re.search(re.escape(t) + r"(?!\w)", pencere) for t in ets):
        s.append(("WARN", "ETİKET YERİ", "görünen ilk satırlarda etiket var; etiketler en alta"))

    links = LINK_RE.findall(duz)
    s.append(("WARN" if links else "PASS", "LİNK",
              "açıklamada link var; tıklanmaz, bio'ya ya da DM'e taşı" if links else "link yok"))

    soru = "?" in duz or "👇" in duz
    s.append(("PASS" if soru else "WARN", "YORUM ÇAĞRISI",
              "yorum sorusu var" if soru else "yorum sorusu yok; izleyiciyi kendi cevabını yazmaya çağır"))

    n = gorunmez_say(duz)
    s.append(("WARN" if n else "PASS", "GÖRÜNMEZ KARAKTER",
              f"{n} adet (yükleyici siler)" if n else "yok"))
    s.append(("WARN" if "—" in duz else "PASS", "EM DASH",
              f"{duz.count('—')} adet (yükleyici virgüle çevirir)" if "—" in duz else "yok"))
    return s


def kutu(metin, genislik=52):
    pencere = metin.strip()[:KESIM]
    print("\n  AKIŞTA GÖRÜNEN")
    print("  +" + "-" * (genislik + 2) + "+")
    for ham in pencere.split("\n"):
        for satir in textwrap.wrap(ham, genislik) or [""]:
            print(f"  | {satir:<{genislik}} |")
    son = "... devamı" if len(metin.strip()) > KESIM else "(tamamı sığıyor)"
    print("  +" + "-" * (genislik - len(son)) + f" {son} +")


def dosya_oku(yol):
    if os.path.isdir(yol):
        yol = os.path.join(yol, "aciklama.txt")
    return yol, open(yol, encoding="utf-8").read()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); sys.exit(2)
    temiz_goster = "--temiz" in sys.argv
    yollar = [a for a in args if os.path.exists(os.path.join(a, "aciklama.txt")) or a.endswith(".txt")]
    kotu = 0
    for yol in yollar:
        dosya, metin = dosya_oku(yol)
        sonuc = denetle(metin)
        fails = sum(1 for d, _, _ in sonuc if d == "FAIL")
        warns = sum(1 for d, _, _ in sonuc if d == "WARN")
        kotu += bool(fails)
        if len(yollar) > 1:
            print(f"{'DÜZELT' if fails else ('BAK' if warns else 'HAZIR'):<7} {dosya}  "
                  + "; ".join(f"{k}: {a}" for d, k, a in sonuc if d != "PASS"))
            continue
        print(f"\nAÇIKLAMA DENETİMİ  ·  {dosya}")
        kutu(metin)
        print()
        for d, k, a in sonuc:
            print(f"  {d:<5} {k:<18} {a}")
        print(f"\n  SONUÇ  {'DÜZELT' if fails else ('BAK' if warns else 'HAZIR')}")
        if temiz_goster:
            temiz, notlar = temizle(metin)
            print("\n--- Instagram'a gidecek metin ---\n" + temiz)
            for n in notlar:
                print("  *", n)
        print()
    sys.exit(1 if kotu else 0)


if __name__ == "__main__":
    main()
