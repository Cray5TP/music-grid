"""Chord segments with Chordino (NNLS-Chroma Vamp plugin), run through the sonic-annotator command line."""
import csv
import glob
import io
import os
import shutil
import subprocess

import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.environ.get("MUSIC_GRID_TOOLS", os.path.join(ROOT, "tools"))


def sonic_annotator():
    exe = os.environ.get("SONIC_ANNOTATOR")
    if exe:
        return exe
    hits = glob.glob(os.path.join(TOOLS, "**", "sonic-annotator*"), recursive=True)
    hits = [h for h in hits if os.path.isfile(h) and not h.endswith((".zip", ".gz", ".txt", ".md"))]
    found = hits[0] if hits else shutil.which("sonic-annotator")
    if not found:
        raise SystemExit("sonic-annotator not found. Run: python fetch_tools.py (or set SONIC_ANNOTATOR)")
    return found


def parse(csv_text, dur, min_len=0.3):
    """sonic-annotator CSV (file, time, label) -> [[start, end, label]].
    Segments shorter than min_len are dropped and their time goes to the previous chord; equal neighbours merge."""
    pts = [(float(r[1]), r[2]) for r in csv.reader(io.StringIO(csv_text)) if len(r) >= 3]
    segs = [[t, pts[i + 1][0] if i + 1 < len(pts) else dur, lab] for i, (t, lab) in enumerate(pts)]
    segs = [s for s in segs if s[1] - s[0] >= min_len]
    for a, b in zip(segs, segs[1:]):
        a[1] = b[0]
    merged = []
    for s in segs:
        if merged and merged[-1][2] == s[2]:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return merged


def raw(wav):
    """The plugin's own CSV output, unprocessed."""
    vamp = os.environ.get("MUSIC_GRID_VAMP", os.path.join(TOOLS, "vamp"))
    env = dict(os.environ, VAMP_PATH=os.pathsep.join(p for p in (vamp, os.environ.get("VAMP_PATH", "")) if p))
    return subprocess.run([sonic_annotator(), "-d", "vamp:nnls-chroma:chordino:simplechord", "-w", "csv",
                          "--csv-stdout", wav], capture_output=True, text=True, encoding="utf-8",
                         errors="replace", env=env, check=True).stdout


def run(wav, min_len=0.3):
    return parse(raw(wav), sf.info(wav).duration, min_len)
