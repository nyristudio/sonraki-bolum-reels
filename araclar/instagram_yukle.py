"""Onaylı ve henüz yayınlanmamış bölümleri Instagram'a Reels olarak gönderir.

GitHub Actions içinde çalışır (bkz. .github/workflows/yayinla.yml).
Gizli anahtar: IG_ACCESS_TOKEN (depo Secrets; isteğe bağlı IG_USER_ID). Koda yazılmaz.

Bir bölüm şu durumda yayınlanır:
  videolar/<bölüm>/KULLANICI_ONAYI var  (kullanıcı "paylaş" dedi)
  videolar/<bölüm>/yayin.json yok       (daha önce yayınlanmamış)
Video ve kapak GitHub'ın herkese açık ham dosya adresiyle Instagram'a verilir.

Kilit: yalnızca @cizgiseltarihai hesabına paylaşılır; @cizgikesitai, @dumanlikent.ai ve @milyonlukhayat.ai'ye asla.
"""
import calendar, glob, json, os, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

TESHIS = []
HEDEF = "cizgiseltarihai"  # bu deponun TEK hesabı (tarih serisi; kullanıcı onayı 2026-12-10 23:01)
BILINEN_ID = ["17841427421688330"]  # business_discovery için başlangıç noktası
YASAK = {"cizgikesitai", "dumanlikent.ai", "milyonlukhayat.ai"}
TOKEN = "".join(os.environ.get("IG_ACCESS_TOKEN", "").split()).strip("'\"")
API = ("https://graph.instagram.com/v21.0" if TOKEN.startswith("IG")
       else "https://graph.facebook.com/v21.0")
IG_USER_ID = os.environ.get("IG_USER_ID", "").strip() or "17841423072928479"  # @cizgiseltarihai (eski adı @milyonlukhayat.ai)
REPO = os.environ.get("GITHUB_REPOSITORY", "nyristudio/sonraki-bolum-reels")


def call(method, path, soft=False, **params):
    params["access_token"] = TOKEN
    q = urllib.parse.urlencode(params)
    req = (urllib.request.Request(f"{API}/{path}?{q}") if method == "GET"
           else urllib.request.Request(f"{API}/{path}", data=q.encode(), method="POST"))
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        msg = e.read().decode()[:500]
        if soft:
            return {"error": msg}
        sys.exit(f"Instagram hatası ({path}): {msg}")


def public_url(path, sha):
    return f"https://raw.githubusercontent.com/{REPO}/{sha}/{path}"


def find_account():
    global API
    if API.endswith("graph.instagram.com/v21.0"):
        r = call("GET", "me", fields="user_id,username")
        return str(r.get("user_id", "")), r.get("username")
    pr = call("GET", "me/accounts", soft=True, fields="name,instagram_business_account{id,username}")
    igs = [p["instagram_business_account"] for p in pr.get("data", []) if p.get("instagram_business_account")]
    print("Anahtarın gördüğü Instagram hesapları:", [a.get("username") for a in igs])
    TESHIS.append(f"anahtar ilk2={TOKEN[:2]} uzunluk={len(TOKEN)}; FB hesaplar={[a.get('username') for a in igs]}; "
                  f"FB sayfa={len(pr.get('data', []))}; FB hata={str(pr.get('error',''))[:160]}")
    if not igs:  # anahtar bir Sayfa anahtarı olabilir: me = sayfa
        me = call("GET", "me", soft=True, fields="id,name,instagram_business_account{id,username}")
        perm = call("GET", "me/permissions", soft=True)
        TESHIS.append(f"me={{k: v for k, v in me.items() if k != 'error'}} hata={str(me.get('error',''))[:120]}; "
                      f"izinler={[p.get('permission') for p in perm.get('data', []) if p.get('status') == 'granted']}")
        if me.get("instagram_business_account"):
            igs = [me["instagram_business_account"]]
    aday = [a for a in igs if a.get("username") == HEDEF]
    if not aday:  # reklam hesabına bağlı Instagram hesapları (ads_management izni)
        ra = call("GET", "me/adaccounts", soft=True, fields="name")
        for acc in ra.get("data", []):
            for alan in ("connected_instagram_accounts", "instagram_accounts"):
                r = call("GET", f"{acc['id']}/{alan}", soft=True, fields="id,username")
                bulunan = [a.get("username") for a in r.get("data", [])]
                TESHIS.append(f"{acc['id']}/{alan}: {bulunan or str(r.get('error',''))[:100]}")
                aday += [a for a in r.get("data", []) if a.get("username") == HEDEF]
            if aday: break
        if not ra.get("data"): TESHIS.append(f"reklam hesabı yok: {str(ra.get('error',''))[:100]}")
    if not aday:  # hedef hesabı kullanıcı adından bul
        for kaynak in BILINEN_ID:
            r = call("GET", kaynak, soft=True, fields=f"business_discovery.username({HEDEF}){{id,username}}")
            bd = r.get("business_discovery")
            TESHIS.append(f"discovery {kaynak}: {bd or str(r.get('error',''))[:140]}")
            if bd and bd.get("id"):
                aday = [bd]; break
    if len(aday) == 1:
        return aday[0]["id"], aday[0].get("username")
    if len(aday) > 1:
        sys.exit("Birden fazla hesap var; IG_USER_ID secret'ını ekleyin.")
    API = "https://graph.instagram.com/v21.0"  # Instagram girişi anahtarı olabilir
    r = call("GET", "me", soft=True, fields="user_id,username")
    TESHIS.append(f"IG giriş: {r.get('username')} / hata={str(r.get('error',''))[:160]}")
    return str(r.get("user_id", "")), r.get("username")


def publish(folder, sha, uid):
    caption = open(os.path.join(folder, "aciklama.txt"), encoding="utf-8").read().strip()
    try:  # 5 etiket sınırı, görünmez karakter, em dash (araclar/aciklama_kontrol.py)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from aciklama_kontrol import temizle
        caption, notlar = temizle(caption)
        for n in notlar:
            print("  açıklama:", n)
    except Exception as e:  # noqa - denetim hatası yayını durdurmaz
        print("  açıklama denetimi atlandı:", e)
    box = call("POST", f"{uid}/media", media_type="REELS",
               video_url=public_url(f"{folder}/video.mp4", sha),
               cover_url=public_url(f"{folder}/kapak.jpg", sha),
               caption=caption, share_to_feed="true")
    cid = box["id"]
    print(folder, "→ kapsayıcı", cid)
    for _ in range(90):
        info = call("GET", cid, fields="status_code,status")
        st = info.get("status_code")
        print("  durum:", st, info.get("status", ""))
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram videoyu işleyemedi: {folder}")
        time.sleep(10)
    res = call("POST", f"{uid}/media_publish", creation_id=cid)
    link = call("GET", res["id"], fields="permalink").get("permalink")
    print("  yayınlandı:", link)
    with open(os.path.join(folder, "yayin.json"), "w") as f:
        json.dump({"media_id": res["id"], "link": link,
                   "zaman": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}, f, ensure_ascii=False, indent=1)


def main():
    global IG_USER_ID
    todo = sorted(d for d in glob.glob("videolar/*")
                  if os.path.exists(f"{d}/KULLANICI_ONAYI") and not os.path.exists(f"{d}/yayin.json"))
    if not todo:
        print("Yayınlanacak yeni bölüm yok."); return
    # Çift paylaşım koruması: son yayından 90 dk geçmediyse bekle (ZORLA=true hariç)
    son = 0
    for y in glob.glob("videolar/*/yayin.json"):
        try:
            z = json.load(open(y)).get("zaman", "")
            son = max(son, calendar.timegm(time.strptime(z, "%Y-%m-%d %H:%M UTC")))
        except Exception:
            pass
    if os.environ.get("ZORLA", "").lower() != "true" and time.time() - son < 90 * 60:
        print("Son yayından 90 dk geçmedi; bu tur atlandı."); return
    if not TOKEN:
        sys.exit("IG_ACCESS_TOKEN secret'ı bu depoda tanımlı değil. Bekleyen: " + ", ".join(todo))
    if not IG_USER_ID:
        IG_USER_ID, _ = find_account()
    if not IG_USER_ID:
        sys.exit("Instagram hesabı bulunamadı; IG_USER_ID secret'ını ekleyin.")
    name = call("GET", IG_USER_ID, fields="username").get("username")
    print("Hesap:", name, "| API:", API)
    if name != HEDEF or name in YASAK:
        sys.exit(f"Hesap @{name}; bu projenin videoları yalnızca @{HEDEF} hesabına atılır.")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    publish(todo[0], sha, IG_USER_ID)  # her çalışmada en fazla 1 Reels


if __name__ == "__main__":
    # Sonucu depoya not düşer (Actions kayıtları dışarıdan okunamadığı için)
    try:
        main()
        durum = "OK"
    except SystemExit as e:
        durum = f"HATA: {e} | " + " ; ".join(TESHIS)
        raise
    finally:
        os.makedirs("videolar", exist_ok=True)
        with open("videolar/son_durum.txt", "w", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()) + " | " + durum + "\n")
