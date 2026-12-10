# Sonraki Bölüm Reels

"Sonraki Bölüm" tarzında, izleyicinin yorumlarla yön verdiği interaktif hikâye Reels'leri üreten hat.
İlk bölüm: **Büyük İkramiye** (`videolar/001-buyuk-ikramiye/video.mp4`, 35 sn, 1080×1920).

## Format nasıl çalışıyor

| Öğe | Nasıl yapılıyor |
|---|---|
| Çizimler | Yapay zekâ ile üretilmiş **sabit** resimler; hep aynı karakter (beyaz yuvarlak kafa, lacivert şapka, siyah kapüşonlu), kalın çizgi, pembe neon + turuncu ışık |
| Hareket | Gerçek animasyon yok: yavaş zoom/kaydırma (Ken Burns), kesmede küçük zoom vuruşu, vurgu anında sarsıntı |
| Anlatım | "Sen" diye anlatan ikinci tekil şahıs hikâye, derin erkek anlatıcı sesi |
| HUD | Üstte oyun ekranı gibi sayaçlar (NAKİT / ARAYAN / DİKKAT %) + pembe "1. GÜN" etiketi |
| Ara kartlar | Krem zeminli bilgi grafikleri (ızgara, sayan rakam), siyah "KURAL 1" kartı, dev başlık kartı |
| Altyazı | Kalın beyaz, siyah konturlu, 1–2 satır, seslendirmeyle kelime kelime senkron |
| Bitiş | "Yorumlara tek kelime yaz" + iki seçenek butonu → yorum etkileşimi, sonraki bölüm oylamayla |

## Klasörler

```
assets/      sahne resimleri + ElevenLabs seslendirmesi
scripts/     render.py (görüntü + animasyon), build_audio.sh (müzik, efekt, miks)
output/      bitmiş videolar
PROMPTS.md   seslendirme metni, ses ayarları, görsel promptları, eksik sahneler
```

## Çalıştırma

```bash
pip install -r requirements.txt     # ffmpeg de kurulu olmalı
python3 scripts/render.py           # output/video.mp4 (sessiz)
bash scripts/build_audio.sh         # videolar/001-buyuk-ikramiye/video.mp4 (sesli)
python3 scripts/render.py 7.0 18    # sadece o saniyelerden test karesi çıkarır
```

Fontlar: Inter ExtraBold (altyazı), Anton (başlık), DejaVu Sans Mono (etiketler). Yolları `scripts/render.py` başında.

## Yeni bölüm eklemek

1. `PROMPTS.md` tarifine göre 9:16 sahne resimlerini üret, `assets/` içine koy.
2. Metni ElevenLabs'ta seslendir, kelime zamanlamalarını al.
3. `render.py` içinde `CAPS` (altyazı zamanları), `SCENES` (sahne aralıkları) ve kart metinlerini güncelle.
4. `build_audio.sh` içindeki `CUTS` zamanlarını sahne kesimlerine eşitle.

## Instagram'a yayın

- Bölüm klasörü: `videolar/NNN-ad/` → `video.mp4`, `kapak.jpg`, `aciklama.txt`.
- Kullanıcı "paylaş" deyince klasöre `KULLANICI_ONAYI` eklenir ve push edilir; `.github/workflows/yayinla.yml`
  `araclar/instagram_yukle.py` ile Reels olarak yükler, sonucu `yayin.json`'a yazar.
- Zamanlama: `yayinla.yml` her gün İstanbul saatiyle 09:00'dan başlayıp 2 saat arayla (09, 11, 13, 15, 17, 19) çalışır; her çalışmada sıradaki onaylı ve yayınlanmamış 1 bölümü (klasör adı sırasıyla) paylaşır. Toplu video eklerken commit mesajına `[skip ci]` yaz ki push anında yayın tetiklenmesin.
- Gerekli secret: `IG_ACCESS_TOKEN` (isteğe bağlı `IG_USER_ID`). Paylaşım yalnızca @cizgiseltarihai hesabına (Küfürlü Tarih serisi); @cizgikesitai, @dumanlikent.ai ve @milyonlukhayat.ai'ye kilitli.
- Kapak ve profil fotoğrafı: `python3 scripts/brand.py` (profil: `assets/profil.png`, Instagram'dan elle yüklenir).

## Ekran düzeni kuralları

- Üstteki sayaç ekranı (NAKİT / ARAYAN / DİKKAT) Instagram arayüzünün altında kalmasın: `HUD_Y = 320`, kenar boşluğu 60 px.
- Altyazılar y≈1440, seçim butonları y≈1640 (alttaki açıklama/kullanıcı adı alanının üstünde).
