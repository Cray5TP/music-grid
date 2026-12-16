"""Renders the README images (English + Korean twin) from the HTML files here.

    python assets/src/render.py            # all stills; names ending in .ko use page.html#ko
Numbers come from analysis/results.json (python analysis/evaluate.py) via data.js.
"""
import json
import pathlib
import sys

import numpy as np
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent
SIZES = {"hero": (1280, 640), "results": (1280, 720), "table": (1280, 720)}


def write_data():
    res = json.loads((HERE.parent.parent / "analysis" / "results.json").read_text())
    c = res["cases"]
    ok = [r for r in c if r["bpm_err_pct"] < 1]
    audio, secs = sum(r["audio_sec"] for r in c), sum(r["beat_sec"] + r["chord_sec"] for r in c)
    d = dict(cases=c, n=len(c), audio_sec=round(audio), analysis_sec=round(secs), speed=round(audio / secs, 1),
             beat_f=round(float(np.mean([r["beat_f"] for r in c])), 2),
             downbeat_f=round(float(np.mean([r["downbeat_f"] for r in c])), 2),
             chord_acc=round(float(np.mean([r["chord_acc"] for r in c])) * 100, 1),
             bpm_ok=len(ok), bpm_ok_max_err=round(max(r["bpm_err_pct"] for r in ok), 2))
    (HERE / "data.js").write_text("const D=" + json.dumps(d) + ";")
    print({k: v for k, v in d.items() if k != "cases"})


def shoot(page, name, w, h):
    base, _, lang = name.partition(".")
    page.set_viewport_size({"width": w, "height": h})
    page.goto("about:blank")  # a hash-only change would not reload the page
    page.goto((HERE / f"{base}.html").as_uri() + ("#ko" if lang else ""))
    page.wait_for_load_state("networkidle")
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(OUT / f"{name}.png"), clip={"x": 0, "y": 0, "width": w, "height": h})
    print("wrote", OUT / f"{name}.png")


if __name__ == "__main__":
    write_data()
    names = sys.argv[1:] or [n + s for n in SIZES for s in ("", ".ko")]
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(device_scale_factor=2)
        for n in names:
            shoot(page, n, *SIZES[n.split(".")[0]])
        b.close()
