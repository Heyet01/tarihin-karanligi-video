"""Real stock video clips for a few scenes (free: Wikimedia Commons, public domain / CC0 only).

attach(job, workdir, max_clips=2) sets scene["clip_path"] on up to max_clips scenes (never scene 1 = cover)
whose English scene description matches a clip theme. Any failure just leaves the scene as a still image.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "TarihinKaranligiBot/1.0 (https://github.com/Heyet01/tarihin-karanligi-video)"
FREE = ("public domain", "cc0", "pd-", "pdm")
# skip diagrams, gadgets, satellite pictures, renders and old films: not atmospheric footage
BAD = ("alarm", "detector", "display", "laser", "cira", "satellite", "label", "map", "diagram", "render",
       "blender", "simulation", "animation", "princess", "film", "movie", "trailer", "flameless", "march",
       "protest", "news", "interview", "lecture", "game", "logo", "chart", "dispersion", "aftermath")

# (words in the scene description, Commons search)
THEMES = [
    (("candle", "candlelight"), "candle flame"),
    (("torch", "flame", "fire", "burning", "blaze", "bonfire"), "fire flames"),
    (("sea", "ocean", "wave", "ship", "fleet", "galley", "harbor", "harbour", "coast"), "ocean waves"),
    (("storm", "lightning", "thunder"), "lightning storm"),
    (("rain",), "rain"),
    (("snow", "winter", "blizzard"), "snowfall"),
    (("desert", "dune", "sand"), "desert sand dunes"),
    (("steppe", "grassland", "plain", "meadow"), "grass wind"),
    (("mountain", "peak", "cliff"), "mountains clouds"),
    (("river", "stream", "waterfall"), "river water"),
    (("forest", "trees", "woods"), "forest trees"),
    (("smoke", "fog", "mist"), "smoke"),
    (("star", "stars", "night sky", "moon", "comet", "eclipse"), "night sky stars"),
    (("sky", "clouds", "sunset", "sunrise", "dawn", "dusk"), "clouds timelapse"),
    (("horse", "horses", "cavalry", "rider"), "horses running"),
]


def log(*a):
    print(*a, flush=True)


def _get(params, timeout=30, tries=4):
    url = API + "?" + urllib.parse.urlencode(params)
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8"))
            if "error" in data:
                raise RuntimeError(str(data["error"])[:200])
            if (data.get("query") or {}).get("pages"):
                return data
            last = "empty result"
        except Exception as e:  # noqa: BLE001
            last = e
        log(f"  commons try {k + 1}: {last}")
        time.sleep(4 + 6 * k)
    return {}


def theme_for(desc):
    d = " " + re.sub(r"[^a-z ]", " ", str(desc).lower()) + " "
    for words, query in THEMES:
        if any((" " + w + " ") in d or (" " + w + "s ") in d for w in words):
            return query
    return None


def search(query, used):
    data = _get({"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
                 "gsrsearch": f"{query} filetype:video", "gsrlimit": 25, "prop": "videoinfo",
                 "viprop": "url|size|mediatype|extmetadata|derivatives",
                 "viextmetadatafilter": "LicenseShortName|License"})
    best = []
    pages = sorted((data.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 999))
    for page in pages:
        title = page.get("title", "")
        if any(b in title.lower() for b in BAD):
            continue
        for vi in page.get("videoinfo") or []:
            meta = vi.get("extmetadata") or {}
            lic = " ".join(str((meta.get(k) or {}).get("value", "")) for k in ("LicenseShortName", "License")).lower()
            if not any(f in lic for f in FREE):
                continue
            dur = float(vi.get("duration") or 0)
            if dur and dur < 3:
                continue
            url = None
            for dv in vi.get("derivatives") or []:   # prefer a 720p/480p transcode: small and fast
                src = dv.get("src", "")
                if re.search(r"\.(720|480)p\.", src):
                    url = src
                    if ".720p." in src:
                        break
            url = url or vi.get("url")
            if not url or url in used:
                continue
            h = int(vi.get("height") or 0)
            good = h >= 720 and (not dur or 5 <= dur <= 180)
            # good quality first, then Commons' own relevance order
            best.append((0 if good else (1 if h >= 480 else 2), page.get("index", 999), url, title))
    best.sort()
    return best[0] if best else None


def download(url, path, limit_mb=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        total = 0
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            total += len(chunk)
            if total > limit_mb * 1e6:
                raise RuntimeError("clip too large")
            f.write(chunk)
    return Path(path).stat().st_size > 50_000


def attach(job, workdir, max_clips=2, fallback=("candle flame", "smoke", "clouds timelapse")):
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    scenes = job.get("scenes") or []
    used, done, report = set(), 0, []
    # middle scenes first: scene 1 is the cover, the last scene carries the question
    order = list(range(1, len(scenes) - 1)) + ([len(scenes) - 1] if len(scenes) > 1 else [])
    for i in order:
        if done >= max_clips:
            break
        q = theme_for(scenes[i].get("scene", ""))
        if not q and fallback and 0 < i < len(scenes) - 1:
            q = fallback[(i + done) % len(fallback)]
        if not q:
            continue
        try:
            hit = search(q, used)
            if not hit:
                log(f"  clip: no free clip for '{q}'")
                continue
            _, _, url, title = hit
            ext = Path(urllib.parse.urlparse(url).path).suffix or ".webm"
            path = workdir / f"clip{i}{ext}"
            if download(url, path):
                scenes[i]["clip_path"] = str(path)
                used.add(url)
                done += 1
                report.append({"scene": i + 1, "query": q, "file": title})
                log(f"  clip for scene {i + 1}: {q} -> {title}")
        except Exception as e:  # noqa: BLE001
            log(f"  clip for scene {i + 1} failed: {e}")
    return report
