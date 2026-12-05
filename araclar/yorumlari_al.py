"""Yayınlanmış bölümlerin Instagram yorumlarını çeker ve SAKLA / HARCA oylarını sayar.
Sonuç: videolar/<bölüm>/yorumlar.json (yorumlar + oy sayımı). Anahtar: IG_ACCESS_TOKEN (Secrets).
Tetikleme: istek/yorum_iste.txt değişince veya elle (workflow_dispatch)."""
import glob, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error

TOKEN = "".join(os.environ.get("IG_ACCESS_TOKEN", "").split()).strip("'\"")
API = ("https://graph.instagram.com/v21.0" if TOKEN.startswith("IG")
       else "https://graph.facebook.com/v21.0")
SECENEK = {"SAKLA": ["sakla", "saklа", "saklasın", "sakla!"], "HARCA": ["harca", "harcasın", "harca!"]}


def get(path, **params):
    params["access_token"] = TOKEN
    url = path if path.startswith("http") else f"{API}/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode()[:300]}


def oy(text):
    t = text.lower().replace("İ", "i")
    s = bool(re.search(r"\bsakla", t)); h = bool(re.search(r"\bharca", t))
    return "SAKLA" if s and not h else "HARCA" if h and not s else None


def main():
    for d in sorted(glob.glob("videolar/*")):
        yj = f"{d}/yayin.json"
        if not os.path.exists(yj):
            continue
        mid = json.load(open(yj))["media_id"]
        yorumlar, r = [], get(f"{mid}/comments", fields="id,text,username,timestamp,like_count", limit=50)
        hata = r.get("error")
        while r.get("data"):
            yorumlar += r["data"]
            nxt = r.get("paging", {}).get("next")
            r = get(nxt) if nxt else {}
        info = get(mid, fields="like_count,comments_count")
        sayim = {"SAKLA": 0, "HARCA": 0}
        for y in yorumlar:
            o = oy(y.get("text", ""))
            if o: sayim[o] += 1
        out = {"zaman": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "media_id": mid,
               "begeni": info.get("like_count"), "yorum_sayisi": info.get("comments_count"),
               "oy": sayim, "hata": hata, "yorumlar": yorumlar}
        json.dump(out, open(f"{d}/yorumlar.json", "w"), ensure_ascii=False, indent=1)
        print(d, sayim, "hata:", hata)


if __name__ == "__main__":
    main()
