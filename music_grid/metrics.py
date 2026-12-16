"""Scores against ground truth: beat F-measure and time-weighted chord accuracy (no mir_eval needed)."""
import re

import numpy as np


def f_measure(est, ref, tol=0.07):
    """Beat F-measure: an estimate hits a reference beat if within tol seconds; each beat is used once."""
    est, ref = np.sort(np.asarray(est, float)), np.asarray(ref, float)
    used, hits = np.zeros(len(est), bool), 0
    for r in ref:
        if not len(est):
            break
        d = np.abs(est - r)
        d[used] = np.inf
        j = int(np.argmin(d))
        if d[j] <= tol:
            used[j], hits = True, hits + 1
    if not hits:
        return 0.0
    p, r = hits / len(est), hits / len(ref)
    return 2 * p * r / (p + r)


def norm(label, root_only=False):
    """Drop the bass note of slash chords (C/E -> C); optionally keep only the root (E7 -> E)."""
    label = label.split("/")[0]
    return re.match(r"[A-G][#b]?", label).group(0) if root_only and label != "N" else label


def chord_accuracy(est, ref, root_only=False, step=0.01):
    """Fraction of the reference time (sampled every `step` s) where the estimated chord equals the reference."""
    def at(segs, t):
        return next((norm(l, root_only) for s, e, l in segs if s <= t < e), "N")
    t0, t1 = ref[0][0], ref[-1][1]
    ts = np.arange(t0, t1, step)
    return float(np.mean([at(est, t) == at(ref, t) for t in ts]))
