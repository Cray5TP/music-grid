"""Merge beats and chords into one table: a row per beat with bar, beat-in-bar and the chord sounding there."""
import argparse
import json
import os

import numpy as np

from . import beats as _beats
from . import chords as _chords


def chord_at(segs, t):
    for s, e, lab in segs:
        if s <= t < e:
            return lab
    return "N"


def rows(g, segs):
    """One row per beat. bar counts downbeats seen so far (bar 0 = pickup beats, beat 0).
    The chord is read a quarter beat after the beat: Chordino reports changes slightly late."""
    b, d = np.asarray(g["beats"]), np.asarray(g["downbeats"])
    period = 60 / g["bpm"] if g["bpm"] else 0.0
    out, bar, beat = [], 0, 0
    for t in b:
        if np.any(np.abs(d - t) < 1e-3):
            bar, beat = bar + 1, 1
        elif bar:
            beat += 1
        out.append(dict(time_s=round(float(t), 3), bar=bar, beat=beat, downbeat=int(beat == 1),
                        chord=chord_at(segs, t + 0.25 * period)))
    return out


def analyze(path, octave=None, device="cpu", min_len=0.3):
    sig, sr = _beats.load(path)
    g = _beats.grid(sig, sr, octave, device)
    segs = _chords.run(path, min_len)
    g["chords"] = [[round(s, 3), round(e, 3), lab] for s, e, lab in segs]
    g["rows"] = rows(g, segs)
    return g


def write(g, prefix):
    with open(prefix + ".tsv", "w", encoding="utf-8", newline="") as f:
        f.write("time_s\tbar\tbeat\tdownbeat\tchord\n")
        for r in g["rows"]:
            f.write(f"{r['time_s']:.3f}\t{r['bar']}\t{r['beat']}\t{r['downbeat']}\t{r['chord']}\n")
    with open(prefix + ".json", "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in g.items() if k != "rows"}, f, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audio -> beats, downbeats, BPM and chords (TSV + JSON).")
    ap.add_argument("audio")
    ap.add_argument("--out", help="output prefix (default: next to the audio file, <name>.grid)")
    ap.add_argument("--octave", choices=["double", "half"], help="read the tempo twice or half as fast")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--min-chord", type=float, default=0.3, help="drop chords shorter than this (seconds)")
    o = ap.parse_args(argv)
    g = analyze(o.audio, o.octave, o.device, o.min_chord)
    prefix = o.out or os.path.splitext(o.audio)[0] + ".grid"
    write(g, prefix)
    print(f"BPM {g['bpm']} (x2 {g['alt_bpm']['double']} / x0.5 {g['alt_bpm']['half']}) | {g['meter']} beats per bar | "
          f"{len(g['beats'])} beats | {len(g['downbeats'])} downbeats | {len(g['chords'])} chord segments")
    print(f"wrote {prefix}.tsv and {prefix}.json")
