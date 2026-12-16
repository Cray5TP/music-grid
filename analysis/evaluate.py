"""Measure beat / downbeat / BPM / chord accuracy on synthetic songs with known ground truth.

    python analysis/evaluate.py          # writes analysis/results.json, CPU only
"""
import json
import os
import sys
import tempfile
import time

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from music_grid import beats, chords, metrics, synth  # noqa: E402

CASES = [(bpm, "triads", d) for bpm in (70, 90, 110, 128, 150) for d in (True, False)] + \
        [(bpm, "sevenths", d) for bpm in (90, 120) for d in (True, False)]


def main():
    res, tmp = [], tempfile.mkdtemp()
    for bpm, prog, drums in CASES:
        s = synth.song(bpm, prog, drums)
        wav = os.path.join(tmp, f"{prog}_{bpm}_{'drums' if drums else 'nodrums'}.wav")
        sf.write(wav, s["audio"], s["sr"])
        t0 = time.time()
        g = beats.grid(s["audio"], s["sr"])
        t1 = time.time()
        segs = chords.run(wav)
        t2 = time.time()
        res.append(dict(
            bpm_true=bpm, progression=prog, drums=drums, bpm_est=g["bpm"],
            bpm_err_pct=round(abs(g["bpm"] - bpm) / bpm * 100, 2),
            beat_f=round(metrics.f_measure(g["beats"], s["beats"]), 3),
            downbeat_f=round(metrics.f_measure(g["downbeats"], s["downbeats"]), 3),
            meter=g["meter"], n_beats_est=len(g["beats"]), n_beats_true=len(s["beats"]),
            chord_acc=round(metrics.chord_accuracy(segs, s["chords"]), 3),
            chord_root_acc=round(metrics.chord_accuracy(segs, s["chords"], root_only=True), 3),
            chords_est=[l for _, _, l in segs], beat_sec=round(t1 - t0, 2), chord_sec=round(t2 - t1, 2),
            audio_sec=round(len(s["audio"]) / s["sr"], 1)))
        r = res[-1]
        if r["bpm_err_pct"] > 1:  # tempo-octave miss: try the documented fix
            g2 = beats.grid(s["audio"], s["sr"], octave="double")
            r["fix_double"] = dict(bpm=g2["bpm"], beat_f=round(metrics.f_measure(g2["beats"], s["beats"]), 3))
        print(f"{prog:8} {bpm:3} {'drums' if drums else 'plain':5}  bpm {r['bpm_est']:7}  beatF {r['beat_f']:.3f}  "
              f"downF {r['downbeat_f']:.3f}  chord {r['chord_acc']:.3f} root {r['chord_root_acc']:.3f}", flush=True)

    def mean(key, **where):
        v = [r[key] for r in res if all(r[k] == w for k, w in where.items())]
        return round(float(np.mean(v)), 3)

    summary = {f"{p}_{'drums' if d else 'nodrums'}": {k: mean(k, progression=p, drums=d) for k in
               ("beat_f", "downbeat_f", "chord_acc", "chord_root_acc", "bpm_err_pct")}
               for p in ("triads", "sevenths") for d in (True, False)}
    out = dict(tolerance_s=0.07, model="Beat This! final0 (CPU)", chordino="NNLS-Chroma 1.1 via sonic-annotator 1.7",
               cases=res, summary=summary)
    json.dump(out, open(os.path.join(ROOT, "analysis", "results.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
