"""Buzzy videosunu yayina hazirlar (2026-12-20, kullanici onayi).

Buzzy Yapimcisi ajani videoyu Buzzy'de uretir, sonra buzzy.yml'i su girdilerle baslatir:
VIDEO_URL (https://res-prod.buzzy.now/...mp4), TITLE, DESCRIPTION, TOPIC, CATEGORY, COVER_TEXT.
Bu betik videoyu indirir, uyumlu mp4'e cevirir, kapak cikarir, state.json'u gunceller
(boylece 12:00 videosu o gun atlanir) ve notify.json / tiktok.json yazar.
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
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        raw.write_bytes(r.read())
    log("indirildi:", round(raw.stat().st_size / 1e6, 2), "MB")
    if raw.stat().st_size < 200_000:
        raise SystemExit("video cok kucuk, indirme hatali olabilir")

    ig = dest / "video_ig.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                    "-vf", "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-ar", "48000", "-movflags", "+faststart", str(ig)],
                   check=True, timeout=600)
    (dest / "video_yt.mp4").write_bytes(ig.read_bytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(ig), "-frames:v", "1",
                    "-q:v", "3", str(dest / "cover.jpg")], check=True, timeout=120)
    dur = probe_duration(ig)
    log("video:", dur, "sn")

    repo = os.environ.get("GITHUB_REPOSITORY", "Heyet01/tarihin-karanligi-video")
    owner, name = repo.split("/")
    base = f"https://{owner.lower()}.github.io/{name}/{folder}/"
    full_desc = desc + "\n\n🔔 Her gün yeni bir tarih sırrı: abone ol, devamını kaçırma!"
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
    state = load_state()
    pl = {"topic": topic, "category": category, "part": 0}
    save_state(state, pl, {"title": title}, desc[:500], site, folder, {})
    tiktok = {"date": tr_now().strftime("%Y-%m-%d"), "part": 0, "full": False, "title": title[:90],
              "caption": tiktok_caption(title, full_desc), "video_url": base + "video_ig.mp4", "posted": False,
              "source": "buzzy"}
    (OUT / "tiktok.json").write_text(json.dumps(tiktok, ensure_ascii=False, indent=1), encoding="utf-8")
    (site / "index.html").write_text(
        f'<!doctype html><meta charset="utf-8"><title>Tarihin Karanlığı</title>'
        f'<p>Son video: <a href="{folder}/video_ig.mp4">{folder}</a></p>', encoding="utf-8")
    (OUT / "notify.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    (OUT / "kalite.txt").write_text(
        f"tarih: {tr_now().strftime('%Y-%m-%d %H:%M')} (TR)\nkaynak: BUZZY (yapay zeka video, sahne gorseli/ses Buzzy'den)\n"
        f"run: {run}\nrender: {{\"duration\": {dur}, \"images_ok\": \"buzzy\"}}\nbaslik: {title}\n", encoding="utf-8")
    log("hazir", base)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        OUT.mkdir(exist_ok=True)
        (OUT / "error.txt").write_text(f"Buzzy yayini hazirlanamadi: {e}"[:500], encoding="utf-8")
        raise
