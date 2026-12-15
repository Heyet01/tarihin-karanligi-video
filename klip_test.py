"""One-off test: same script rendered twice - A) only AI images (today's style), B) with 2 real video clips.
Nothing is published; both videos are pushed to the 'klip-test' branch for review."""
import json
import os
import shutil
from pathlib import Path

import render_klip as render
import voicefix
import hookfix  # noqa: F401
import clips

voicefix.install(render)
import pipeline  # noqa: E402

OUT = Path("out/test")
OUT.mkdir(parents=True, exist_ok=True)
work = Path("out/work")

topic = os.environ.get("TOPIC", "").strip()
if topic:
    os.environ["TOPIC"] = topic
job, pl, _ = pipeline.get_job()
job.setdefault("seed", 4242)
print("topic:", pl.get("topic"), "| title:", job.get("title"), flush=True)

info_a = render.render(job, work, OUT / "a_normal.mp4", OUT / "a_normal_yt.mp4")
print("A:", json.dumps(info_a), flush=True)

# reuse the same AI images for B so only the clips differ
for i, sc in enumerate(job["scenes"]):
    p, q = work / f"img{i}.jpg", work / f"alt{i}.jpg"
    if p.exists():
        sc["image_path"] = str(p)
    if q.exists():
        sc["image2_path"] = str(q)
report = clips.attach(job, work / "clips", max_clips=int(os.environ.get("MAX_CLIPS", "2")))
info_b = render.render(job, work, OUT / "b_klipli.mp4", OUT / "b_klipli_yt.mp4")
print("B:", json.dumps(info_b), flush=True)

(OUT / "rapor.json").write_text(json.dumps({"topic": pl.get("topic"), "title": job.get("title"),
                                            "clips": report, "a": info_a, "b": info_b,
                                            "scenes": [{"text": s.get("text"), "scene": s.get("scene"),
                                                        "clip": bool(s.get("clip_path"))} for s in job["scenes"]]},
                                           ensure_ascii=False, indent=1), encoding="utf-8")
for f in ("a_normal_yt.mp4", "b_klipli_yt.mp4", "cover.jpg"):
    (OUT / f).unlink(missing_ok=True)
shutil.rmtree(work, ignore_errors=True)
