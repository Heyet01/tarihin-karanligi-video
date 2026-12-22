"""Buzzy videosunu yayina hazirlar (2026-12-20, kullanici onayi; 2026-12-21 Turkce ses surumu).

Buzzy Yapimcisi ajani videoyu Buzzy'de uretir, sonra buzzy.yml'i su girdilerle baslatir:
VIDEO_URL (https://res-prod.buzzy.now/...mp4), TITLE, DESCRIPTION, TOPIC, CATEGORY, COVER_TEXT,
AUDIO_URLS (virgulle ayrilmis Turk seslendirme kayitlari, sirayla) ve CAPTIONS ('|' ile ayrilmis,
her kaydin Turkce metni; altyazi icin).

2026-12-21: Buzzy'nin video modeli Turkceyi yabanci aksanla/yanlis okuyordu (kullanici geri bildirimi).
Artik konusmalar Buzzy'nin ElevenLabs Turk sesleriyle ayri uretilir; bu betik videonun kendi sesini
arka plan (ortam + muzik) olarak kisar, Turkce kayitlari ustune koyar, altyazi ve kapak yazisi ekler.
Video, ses bitmeden biterse son kare uzatilir.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

from pipeline import OUT, load_state, save_state, tiktok_caption, tr_now, fix_title


def log(*a):
    print(*a, flush=True)


def probe_duration(p):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                             capture_output=True, text=True, timeout=60).stdout.strip()
        return round(float(out), 2)
    except Exception:  # noqa: BLE001
        return 0.0


AUDIO_RE = re.compile(r"^https://[a-z0-9.-]*buzzy\.now/[\w./%-]+\.(mp3|wav|m4a|aac)$")
FONT_CANDIDATES = ["assets/Oswald-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def download(url, path, minsize):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        path.write_bytes(r.read())
    if path.stat().st_size < minsize:
        raise SystemExit(f"indirilen dosya cok kucuk: {path.name}")
    return path


def has_audio(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True, timeout=60).stdout.strip()
    return bool(out)


def font(size):
    from PIL import ImageFont
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    raise SystemExit("yazi tipi bulunamadi")


def tr_upper(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def text_png(text, path, size, max_w=640, fill=(255, 255, 255, 255), stroke=7):
    """Ortali, siyah konturlu yazi PNG'si (gerekirse iki satira boler)."""
    from PIL import Image, ImageDraw
    f = font(size)
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    while size > 30 and any(f.getlength(l) > max_w for l in lines):
        size -= 4
        f = font(size)
    lh = int(size * 1.22)
    wmax = int(max(f.getlength(l) for l in lines)) + 2 * stroke + 20
    im = Image.new("RGBA", (wmax, lh * len(lines) + 2 * stroke + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (wmax - f.getlength(l)) / 2
        d.text((x, 10 + stroke + i * lh), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
    im.save(path)
    return im.size


def chunks(text, n=3):
    w = text.split()
    return [" ".join(w[i:i + n]) for i in range(0, len(w), n)] or [text]


def retime_scenes(raw, scene_durs, voice_durs, workdir, lead=0.4, gap=0.35, tail=0.9):
    """2026-12-22 (kullanici: 'goruntu onden gidiyor ses geriden geliyor'): her sahne, kendi anlatim
    parcasi bitene kadar surer. Video sahnelere bolunur, her sahne kendi sesinin suresine gore
    yavaslatilir/hizlandirilir (0.6-1.6 kat). Yeni video yolu ve her sesin baslangic saniyesi doner."""
    vdur = probe_duration(raw)
    tot = sum(scene_durs)
    bounds = [0.0]
    for d in scene_durs:
        bounds.append(bounds[-1] + d * vdur / tot)
    n, aud = len(scene_durs), has_audio(raw)
    starts, fc, t = [], [], 0.0
    for i, vd in enumerate(voice_durs):
        pre = lead if i == 0 else 0.0
        post = gap if i < n - 1 else tail
        tgt = pre + vd + post
        starts.append(t + pre)
        t += tgt
        a, b = bounds[i], bounds[i + 1]
        f = min(max(tgt / max(b - a, 0.5), 0.6), 1.6)
        fc.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)*{f:.4f},fps=30,"
                  f"tpad=stop_mode=clone:stop_duration=4,trim=0:{tgt:.3f},setpts=PTS-STARTPTS[v{i}]")
        if aud:
            fc.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,aresample=48000,atempo={1 / f:.4f},"
                      f"apad,atrim=0:{tgt:.3f},asetpts=PTS-STARTPTS[a{i}]")
        log(f"sahne {i + 1}: goruntu {b - a:.2f} sn -> {tgt:.2f} sn (ses {vd:.2f} sn, kat {f:.2f})")
    pairs = "".join(f"[v{i}][a{i}]" if aud else f"[v{i}]" for i in range(n))
    fc.append(f"{pairs}concat=n={n}:v=1:a={1 if aud else 0}" + ("[vo][ao]" if aud else "[vo]"))
    out = workdir / "sahneli.mp4"
    maps = ["-map", "[vo]"] + (["-map", "[ao]", "-c:a", "aac", "-b:a", "192k"] if aud else [])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-filter_complex", ";".join(fc), *maps,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(out)],
                   check=True, timeout=900)
    return out, starts


def build_with_voice(raw, audio_urls, captions, cover, workdir, out_path, konusan=False):
    """Buzzy goruntusu + Turk seslendirme + altyazi + kapak yazisi -> out_path. Sure (sn) doner.

    konusan=True (2026-12-21): karakter videoda sesi kendisi dudak senkronuyla soyluyor; ses kayitlari
    sadece altyazi zamanlamasi icin kullanilir, videonun kendi sesi aynen korunur (ustune ses eklenmez)."""
    vids = []
    for i, u in enumerate(audio_urls):
        a = download(u, workdir / f"ses{i}.audio", 5_000)
        wav = workdir / f"ses{i}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(a), "-ac", "1", "-ar", "48000", str(wav)],
                       check=True, timeout=120)
        d = probe_duration(wav)
        if d < 0.5:
            raise SystemExit(f"ses kaydi bos: {i + 1}")
        vids.append((wav, d))
    scenes = [float(x) for x in os.environ.get("SAHNELER", "").replace(" ", "").split(",") if x]
    if scenes and not konusan and len(scenes) == len(vids):
        raw, starts = retime_scenes(raw, scenes, [d for _, d in vids], workdir)
    else:
        if scenes:
            log("SAHNELER ses sayisiyla uyusmuyor, eski zamanlama kullaniliyor")
        t, starts = (float(os.environ.get("KONUSAN_START", "0") or 0) if konusan else 0.4), []
        for _, d in vids:
            starts.append(t)
            t += d + (0.0 if konusan else 0.35)
    vdur = probe_duration(raw)
    voice_end = starts[-1] + vids[-1][1]
    total = round(vdur if konusan else max(vdur, voice_end + 0.9), 2)
    log("video", vdur, "sn | ses bitis", round(voice_end, 2), "sn | toplam", total)

    # altyazi parcalari: her kaydin metni 3'er kelimelik parcalara, sure harf sayisina gore paylastirilir
    overlays = []
    for i, (wav_d, cap) in enumerate(zip(vids, captions + [""] * len(vids))):
        cap = (cap or "").strip()
        if not cap:
            continue
        d, s = wav_d[1], starts[i]
        parts = chunks(cap, 3)
        weights = [max(len(p), 1) for p in parts]
        tot, acc = sum(weights), s
        for j, p in enumerate(parts):
            seg = d * weights[j] / tot
            png = workdir / f"alt{i}_{j}.png"
            w, h = text_png(tr_upper(p), png, 98, max_w=930, stroke=10)
            overlays.append((png, acc, acc + seg, "(W-w)/2", "H*0.70"))
            acc += seg
    if cover:
        png = workdir / "kapak.png"
        text_png(tr_upper(cover), png, 172, max_w=960, fill=(255, 214, 64, 255), stroke=13)
        overlays.append((png, 0.0, 1.6, "(W-w)/2", "H*0.16"))

    inputs = ["-i", str(raw)]
    if not konusan:
        for wav, _ in vids:
            inputs += ["-i", str(wav)]
    for png, *_ in overlays:
        inputs += ["-i", str(png)]
    nv = 0 if konusan else len(vids)
    fc = []
    pad = max(0.0, total - vdur)
    v = "[0:v]scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,fps=30"
    if pad > 0.05:
        v += f",tpad=stop_mode=clone:stop_duration={pad:.2f}"
    fc.append(v + "[v0]")
    cur = "v0"
    for k, (png, a, b, x, y) in enumerate(overlays):
        idx = 1 + nv + k
        nxt = f"v{k + 1}"
        fc.append(f"[{cur}][{idx}:v]overlay=x={x}:y={y}:enable='between(t,{a:.2f},{b:.2f})'[{nxt}]")
        cur = nxt
    if konusan:
        if not has_audio(raw):
            raise SystemExit("konusan modda videonun kendi sesi yok")
        fc.append(f"[0:a]aresample=48000,apad,atrim=0:{total},loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=0.95[aout]")
    else:
        for i, st in enumerate(starts):
            ms = int(st * 1000)
            fc.append(f"[{i + 1}:a]adelay={ms}|{ms},apad[a{i}]")
        fc.append("".join(f"[a{i}]" for i in range(nv)) + f"amix=inputs={nv}:normalize=0:duration=longest,"
                  f"atrim=0:{total},loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[voice]")
    if konusan:
        pass
    elif has_audio(raw) and os.environ.get("KONUSAN") != "2":  # KONUSAN=2: videonun kendi sesi tamamen kapatilir (2026-12-21)
        fc.append("[voice]asplit=2[vo1][vo2]")
        fc.append(f"[0:a]aresample=48000,apad,atrim=0:{total},volume=0.30[bg]")
        fc.append("[bg][vo1]sidechaincompress=threshold=0.03:ratio=10:attack=20:release=400[bgd]")
        fc.append("[bgd][vo2]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    else:
        fc.append("[voice]alimiter=limit=0.95[aout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
           "-map", f"[{cur}]", "-map", "[aout]", "-t", f"{total}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart", str(out_path)]
    subprocess.run(cmd, check=True, timeout=1200)
    return total


YT_MAX_BYTES = 4_850_000  # Make ucretsiz plan dosya siniri 5 MB (2026-12-21: 45 sn video bos yuklendi)


def make_yt(ig, out):
    """YouTube kopyasi Make'in 5 MB sinirina sigar. 2026-12-22: H.264 yerine HEVC (ayni boyutta daha net),
    720x1280, 2 gecis; boyut tutmazsa daha dusuk hizla yeniden denenir."""
    dur = probe_duration(ig) or 60.0
    for target in (YT_MAX_BYTES * 0.95, YT_MAX_BYTES * 0.85, YT_MAX_BYTES * 0.70):
        vk = min(2500, max(200, int(target * 8 / dur / 1000) - 84))
        common = ["-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx265", "-preset", "medium", "-b:v", f"{vk}k",
                  "-pix_fmt", "yuv420p", "-tag:v", "hvc1"]
        st = str(out) + ".log"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ig), *common, "-x265-params",
                        f"pass=1:stats={st}:log-level=error", "-an", "-f", "null", "/dev/null"], check=True, timeout=1200)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(ig), *common, "-x265-params",
                        f"pass=2:stats={st}:log-level=error", "-c:a", "aac", "-b:a", "80k", "-ac", "2", "-ar", "48000",
                        "-movflags", "+faststart", str(out)], check=True, timeout=1200)
        for f in out.parent.glob(out.name + ".log*"):
            f.unlink()
        d2 = probe_duration(out)
        log("youtube kopyasi:", round(out.stat().st_size / 1e6, 2), "MB", vk, "kbps", d2, "sn")
        if out.stat().st_size <= YT_MAX_BYTES and abs(d2 - dur) < 1.5:
            return
    raise SystemExit("youtube kopyasi 5 MB altina indirilemedi")


def keep_previous(site, folder):
    """2026-12-22: site yalnizca son klasoru tutuyordu; onizleme, TikTok'a gidecek yayinlanmis videoyu
    siliyordu. Son yayinlanan videonun klasoru yeni siteye de kopyalanir."""
    repo = os.environ.get("GITHUB_REPOSITORY", "Heyet01/tarihin-karanligi-video")
    try:
        with urllib.request.urlopen(f"https://raw.githubusercontent.com/{repo}/refs/heads/state/tiktok.json"
                                    f"?t={os.environ.get('GITHUB_RUN_ID', '0')}", timeout=30) as r:
            u = json.loads(r.read()).get("video_url", "")
        m = re.match(r"^(https://[a-z0-9-]+\.github\.io/[\w.-]+/(\d{4}-\d\d-\d\d-b\d+)/)video_ig\.mp4$", u)
        if not m or m.group(2) == folder:
            return
        old = site / m.group(2)
        old.mkdir(parents=True, exist_ok=True)
        for name, least in (("video_ig.mp4", 200_000), ("video_yt.mp4", 200_000), ("meta.json", 50), ("cover.jpg", 500)):
            download(m.group(1) + name, old / name, least)
        log("onceki yayin korundu:", m.group(2))
    except (Exception, SystemExit) as e:  # noqa: BLE001 - eski video alinamazsa yeni video yine de yayinlanir
        log("onceki yayin korunamadi:", e)


def main():
    url = os.environ.get("VIDEO_URL", "").strip()
    if not re.match(r"^https://[a-z0-9.-]*buzzy\.now/[\w./%-]+\.mp4$", url):
        raise SystemExit("gecersiz VIDEO_URL (sadece buzzy.now mp4 kabul edilir)")
    title = re.sub(r"[<>]", "", os.environ.get("TITLE", "").strip())[:90] or "Tarihin Karanlığı"
    desc = re.sub(r"[<>]", "", os.environ.get("DESCRIPTION", "").strip())[:4000]
    topic = os.environ.get("TOPIC", "").strip()[:200]
    category = os.environ.get("CATEGORY", "").strip()[:80] or "Türk mitolojisi ve destanları"
    cover = os.environ.get("COVER_TEXT", "").strip()[:40]

    run = os.environ.get("GITHUB_RUN_ID", "local")
    folder = tr_now().strftime("%Y-%m-%d") + "-b" + run
    site = OUT / "site"
    dest = site / folder
    dest.mkdir(parents=True, exist_ok=True)
    raw = OUT / "buzzy_raw.mp4"
    download(url, raw, 200_000)
    log("indirildi:", round(raw.stat().st_size / 1e6, 2), "MB")
    try:
        hiz = float(os.environ.get("HIZ", "1") or 1)
    except ValueError:
        hiz = 1.0
    if 0.8 <= hiz <= 1.3 and abs(hiz - 1.0) > 0.01:  # 2026-12-22: konusma biraz hizli olsun (kullanici istegi)
        fast = OUT / "buzzy_hizli.mp4"
        if has_audio(raw):
            fc = ["-filter_complex", f"[0:v]setpts=PTS/{hiz}[v];[0:a]atempo={hiz}[a]", "-map", "[v]", "-map", "[a]",
                  "-c:a", "aac", "-b:a", "192k"]
        else:
            fc = ["-vf", f"setpts=PTS/{hiz}"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), *fc, "-c:v", "libx264", "-preset", "medium",
                        "-crf", "17", "-pix_fmt", "yuv420p", str(fast)], check=True, timeout=600)
        raw = fast
        log("hiz uygulandi:", hiz)

    audio_urls = [u.strip() for u in os.environ.get("AUDIO_URLS", "").split(",") if u.strip()]
    for u in audio_urls:
        if not AUDIO_RE.match(u):
            raise SystemExit("gecersiz ses adresi (sadece buzzy.now mp3/wav kabul edilir)")
    captions = [c.strip() for c in os.environ.get("CAPTIONS", "").split("|")]
    ig = dest / "video_ig.mp4"
    if audio_urls:
        work = OUT / "buzzy_work"
        work.mkdir(parents=True, exist_ok=True)
        build_with_voice(raw, audio_urls, captions, cover, work, ig, konusan=os.environ.get("KONUSAN") == "1")
        log("Turkce seslendirme eklendi:", len(audio_urls), "kayit")
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                        "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart", str(ig)],
                       check=True, timeout=600)
    make_yt(ig, dest / "video_yt.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(ig), "-frames:v", "1",
                    "-q:v", "3", str(dest / "cover.jpg")], check=True, timeout=120)
    dur = probe_duration(ig)
    log("video:", dur, "sn")

    repo = os.environ.get("GITHUB_REPOSITORY", "Heyet01/tarihin-karanligi-video")
    owner, name = repo.split("/")
    base = f"https://{owner.lower()}.github.io/{name}/{folder}/"
    full_desc = desc + "\n\n🔔 Yeni tarih sırları için abone ol, devamını kaçırma!"
    meta = {
        "action": "publish", "folder": folder, "title": title, "description": full_desc,
        "fact_check": "", "cover_text": cover, "script": desc[:500], "duration": dur,
        "images_ok": "buzzy", "scenes": 0, "yt_mb": round(ig.stat().st_size / 1e6, 2),
        "video_ig_url": base + "video_ig.mp4", "video_yt_url": base + "video_yt.mp4",
        "cover_url": base + "cover.jpg", "topic": topic, "part": 0, "source": "buzzy",
    }
    meta["yt_snippet"] = json.dumps({"title": title, "description": full_desc, "categoryId": "27",
                                     "defaultLanguage": "tr", "defaultAudioLanguage": "tr"})
    (dest / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    (site / ".nojekyll").write_text("")
    keep_previous(site, folder)
    state = load_state()
    pl = {"topic": topic, "category": category, "part": 0}
    save_state(state, pl, {"title": title}, desc[:500], site, folder, {})
    tiktok = {"date": tr_now().strftime("%Y-%m-%d"), "part": 0, "full": False, "title": title[:90],
              "caption": tiktok_caption(title, full_desc).replace("her gün yeni bir tarih sırrı!", "yeni tarih sırlarını kaçırma!"), "video_url": base + "video_ig.mp4", "posted": False,
              "source": "buzzy"}
    (OUT / "tiktok.json").write_text(json.dumps(tiktok, ensure_ascii=False, indent=1), encoding="utf-8")
    (site / "index.html").write_text(
        f'<!doctype html><meta charset="utf-8"><title>Tarihin Karanlığı</title>'
        f'<p>Son video: <a href="{folder}/video_ig.mp4">{folder}</a></p>', encoding="utf-8")
    # 2026-12-22: paylasimi Buffer yapiyor (yapay zeka etiketi icin); Make "publish" yoluna girmez.
    # Sitedeki meta.json "publish" kalir: onizleme_yayinla.yml yedek yol olarak calisir.
    (OUT / "notify.json").write_text(json.dumps({**meta, "action": "buffer"}, ensure_ascii=False), encoding="utf-8")
    (OUT / "kalite.txt").write_text(
        f"tarih: {tr_now().strftime('%Y-%m-%d %H:%M')} (TR)\nkaynak: BUZZY (yapay zeka video, sahne gorseli/ses Buzzy'den)\n"
        f"ses: {'Turk seslendirme ' + str(len(audio_urls)) + ' kayit' if audio_urls else 'Buzzy videosunun kendi sesi'}\n"
        f"run: {run}\nrender: {{\"duration\": {dur}, \"images_ok\": \"buzzy\"}}\nbaslik: {title}\n", encoding="utf-8")
    log("hazir", base)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        OUT.mkdir(exist_ok=True)
        (OUT / "error.txt").write_text(f"Buzzy yayini hazirlanamadi: {e}"[:500], encoding="utf-8")
        raise
