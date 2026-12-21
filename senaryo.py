"""ChatGPT senaryo yazari (2026-12-21, kullanici onayi).

Her sabah GitHub Actions bunu calistirir: ChatGPT (OpenAI API) gunun Buzzy videosu icin
konu, uc parca Turkce seslendirme metni, Ingilizce goruntu promptu, baslik, aciklama ve kapak yazisi
uretir; sonuc out/senaryo.json'a yazilir (workflow bunu state dalina kaydeder).
Buzzy Yapimcisi ajani 10:23'te bu dosyayi okuyup sesi ve goruntuyu Buzzy'de uretir.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path("out")
MODELS = [m.strip() for m in os.environ.get("OPENAI_MODELS", "gpt-5,gpt-4.1,gpt-4o").split(",") if m.strip()]
if os.environ.get("USE_CODEX") == "1":
    MODELS = ["chatgpt-plus"]
CATS = ["Osmanlı", "Selçuklu ve erken Türk", "İlk Türk devletleri ve Orta Asya",
        "Türk mitolojisi ve destanları", "Dünya gizemleri"]
# Haftalik plan: pzt=0 ... paz=6
PLAN = {0: "Osmanlı", 1: "Türk mitolojisi ve destanları", 2: "Dünya gizemleri",
        3: "Türk mitolojisi ve destanları", 4: "Selçuklu ve erken Türk",
        5: "Türk mitolojisi ve destanları", 6: "Dünya gizemleri"}

SYSTEM = """Sen Türkçe tarih ve mitoloji kısa videoları (YouTube Shorts, Instagram Reels, TikTok) için senaryo yazan usta bir belgesel yazarısın. Kanal adı: Tarihin Karanlığı. Videolar 40-45 saniye, dikey, sinematik; bir anlatıcı (belgesel sesi) hikâyeyi anlatır. Görüntüyü bir yapay zekâ video modeli üretir ve videoda KİMSE KONUŞMAZ; bütün Türkçe sesler profesyonel Türk seslendirme sanatçısı sesleriyle ayrı okunur ve altyazı olarak da gösterilir.

KURALLAR:
- GERÇEK tarih veya bilinen destan/rivayet; uydurma bilgi, uydurma sayı, uydurma söz YOK. Emin olmadığın ayrıntıyı yazma. Efsane ise mutlaka 'destana göre' ya da 'rivayete göre' diye belirt.
- Siyasi kutuplaştırıcı konular, son yüz yılın acılı olayları, şiddet ayrıntısı yok.
- Seslendirme metinleri (p1, p2, p3) TDK yazımına uygun, kusursuz Türkiye Türkçesi. Bütün Türkçe harfler doğru (ç ğ ı İ ö ş ü).
- Seslendirme metinlerinde RAKAM YOK: bütün sayıları yazıyla yaz (1071 -> bin yetmiş bir). Roma rakamı, kısaltma, sembol, parantez, tırnak, emoji, yabancı kelime yok. Cümleler kısa, doğal duraklı.
- p1 anlatıcı açılışı ve olayın başı (40-55 kelime): ilk cümle güçlü kanca (soru ya da şaşırtıcı bilgi), sonra kim, nerede, ne zaman.
- p2 olayın devamı ve doruk noktası (35-50 kelime), anlatıcı ağzından; somut ve doğrulanabilir ayrıntılar. Karaktere söz yakıştırma; yalnızca kaynaklarda geçen bir söz varsa 'dediği rivayet edilir' diye ver.
- p3 anlatıcı kapanışı (10-18 kelime): sonuç ve izleyiciye merak bırakan bir soru.
- video_prompt İNGİLİZCE, 45 saniyelik 4 çekim, metinle aynı sırada: (1) 0-5 sn çarpıcı açılış görüntüsü, (2) olayın başı, (3) doruk noktası ve ana karakter (ağzı kapalı, konuşmuyor; bakış, duruş, rüzgâr, ateş gibi hareketler), (4) epik kapanış. Kimse konuşmaz. Döneme uygun kıyafet, silah, mimari ayrıntılarını açıkça yaz.
- title en fazla 60 karakter, merak uyandıran, sonunda 1 emoji. cover_text tam 2 kelime BÜYÜK HARF. description: 2 kısa cümle + izleyiciye bir soru ve 👇 (hashtag yazma). Bu alanlarda çift tırnak, ters bölü ve | kullanma.
- Yalnızca istenen JSON'u döndür."""


def tr_now():
    return datetime.datetime.utcnow() + datetime.timedelta(hours=3)


def log(*a):
    print(*a, flush=True)


def ask_codex(messages):
    """ChatGPT Plus hesabiyla (Codex CLI girisi) - API anahtari gerekmez."""
    import subprocess, tempfile
    parts = []
    for m in messages:
        role = {"system": "TALIMATLAR", "user": "ISTEK", "assistant": "SENIN ONCEKI CEVABIN"}[m["role"]]
        parts.append(f"### {role}\n{m['content']}")
    parts.append("Sadece gecerli tek bir JSON nesnesi yaz. Dosya okuma/yazma ya da komut calistirma yapma. Aciklama ekleme.")
    prompt = "\n\n".join(parts)
    wd = tempfile.mkdtemp()
    outf = os.path.join(wd, "cevap.txt")
    cmd = ["codex", "exec", "--skip-git-repo-check", "--ephemeral", "-s", "read-only", "-C", wd, "-o", outf]
    if os.environ.get("CODEX_MODEL"):
        cmd += ["-m", os.environ["CODEX_MODEL"]]
    cmd.append("-")
    r = subprocess.run(cmd, input=prompt, text=True, capture_output=True, timeout=600)
    if r.returncode != 0 or not os.path.exists(outf):
        raise RuntimeError("codex hata: " + (r.stderr or r.stdout)[-400:])
    txt = open(outf, encoding="utf-8").read().strip()
    m = re.search(r"\{.*\}", txt, re.S)
    if not m:
        raise RuntimeError("codex JSON vermedi: " + txt[:200])
    return json.loads(m.group(0))


def ask(model, messages):
    if model == "chatgpt-plus":
        return ask_codex(messages)
    body = {"model": model, "messages": messages, "response_format": {"type": "json_object"}}
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"],
                                          "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.loads(r.read())
    return json.loads(data["choices"][0]["message"]["content"])


def words(s):
    return len(str(s).split())


def problems(d):
    p = []
    for k in ["topic", "category", "p1", "p2", "p3", "video_prompt", "title", "description", "cover_text"]:
        if not str(d.get(k, "")).strip():
            p.append(f"{k} boş")
    if d.get("category") not in CATS:
        p.append("category listede değil")
    for k, lo, hi in [("p1", 35, 62), ("p2", 30, 55), ("p3", 8, 22)]:
        n = words(d.get(k, ""))
        if not lo <= n <= hi:
            p.append(f"{k} {n} kelime (olması gereken {lo}-{hi})")
        if re.search(r"[0-9]", str(d.get(k, ""))):
            p.append(f"{k} içinde rakam var, sayıları yazıyla yaz")
        if re.search(r"[\"()\[\]|\\/#@&%*]", str(d.get(k, ""))):
            p.append(f"{k} içinde yasak işaret var")
    if len(str(d.get("title", ""))) > 70:
        p.append("title çok uzun")
    if words(d.get("cover_text", "")) != 2:
        p.append("cover_text 2 kelime olmalı")
    for k in ["title", "description", "cover_text"]:
        if re.search(r"[\"|\\]", str(d.get(k, ""))):
            p.append(f"{k} içinde yasak işaret var")
    return p


def main():
    OUT.mkdir(exist_ok=True)
    now = tr_now()
    cat = os.environ.get("CATEGORY") or PLAN[now.weekday()]
    gecmis = []
    gp = Path(os.environ.get("GECMIS", "gecmis.json"))
    if gp.exists():
        try:
            gecmis = json.loads(gp.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            gecmis = []
    used = [g.get("topic", "") for g in gecmis][-120:]
    pool = []
    if Path("topics.txt").exists():
        for line in Path("topics.txt").read_text(encoding="utf-8").splitlines():
            if "|" in line and not line.startswith("#"):
                c, t = [x.strip() for x in line.split("|", 1)]
                if c == cat and t:
                    pool.append(t)
    user = (f"Bugünün kategorisi: {cat}.\n"
            f"Daha önce işlenen konular (TEKRARLAMA, benzerini de seçme):\n- " + "\n- ".join(used or ["(yok)"]) + "\n"
            f"Konu havuzundan öneriler (istersen birini seç, istersen daha güçlüsünü bul):\n- " + "\n- ".join(pool[-40:] or ["(yok)"]) + "\n"
            "Herkesin bildiği büyük isimler ve tuhaf, somut, şaşırtıcı olaylar en çok izleniyor.\n"
            'JSON alanları: {"topic": "konunun kısa adı", "category": "' + cat + '", "character": "ana karakterin adı", '
            '"character_gender": "erkek veya kadın", "p1": "...", "p2": "...", "p3": "...", "video_prompt": "...", '
            '"title": "...", "description": "...", "cover_text": "...", "hashtags": ["konuya özel 2 etiket, # olmadan, Türkçe küçük harf"], '
            '"sources_note": "olayın dayandığı kaynak/destan adı, kısa"}')
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]
    last_err = None
    for model in MODELS:
        for attempt in range(3):
            try:
                d = ask(model, messages)
            except Exception as e:  # noqa: BLE001
                last_err = f"{model}: {e}"
                log("hata", last_err)
                time.sleep(5 + 10 * attempt)
                if "404" in str(e) or "model" in str(e).lower() and "not" in str(e).lower():
                    break
                continue
            p = problems(d)
            if not p:
                d["model"] = model
                d["date"] = now.strftime("%Y-%m-%d")
                d["created"] = now.strftime("%Y-%m-%d %H:%M")
                tags = [re.sub(r"[^\wçğıöşü]", "", str(t).lower().lstrip("#")) for t in (d.get("hashtags") or [])][:2]
                tags = [t for t in tags if t]
                d["description_full"] = (d["description"].strip() + "\n\n🎬 Bu video yapay zekâ ile canlandırılmıştır.\n\n"
                                         + " ".join(["#tarih"] + ["#" + t for t in tags] + ["#keşfet", "#tarihinkaranligi"]))
                (OUT / "senaryo.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
                gecmis.append({"date": d["date"], "topic": d["topic"], "title": d["title"]})
                (OUT / "gecmis.json").write_text(json.dumps(gecmis[-400:], ensure_ascii=False, indent=1), encoding="utf-8")
                log("senaryo hazir:", model, "|", d["topic"], "|", d["title"])
                return
            log("duzeltme istendi:", p)
            messages = messages[:2] + [{"role": "assistant", "content": json.dumps(d, ensure_ascii=False)},
                                       {"role": "user", "content": "Şu sorunları düzelt ve JSON'u tamamen yeniden ver: " + "; ".join(p)}]
    raise SystemExit("senaryo yazilamadi: " + str(last_err))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        OUT.mkdir(exist_ok=True)
        (OUT / "error.txt").write_text(f"ChatGPT senaryosu yazilamadi: {e}"[:500], encoding="utf-8")
        raise
