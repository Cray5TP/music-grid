"""Beats, downbeats and BPM from an audio file with the Beat This! model (ISMIR 2024), CPU by default."""
import os

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CKPT = os.environ.get("MUSIC_GRID_CKPT", os.path.join(ROOT, "models", "beat_this-final0.ckpt"))
_model = {}


def load(path):
    """Audio file -> (mono float32 signal, sample rate). Beat This! resamples internally."""
    try:
        y, sr = sf.read(path, dtype="float32", always_2d=True)
    except Exception as e:  # libsndfile cannot read every container (m4a, some mp3)
        raise SystemExit(f"cannot read {path}: {e}\nconvert it first: ffmpeg -i in.m4a out.wav")
    return y.mean(1), sr


def tempo(beats):
    """(BPM, interval jitter). The model works on a 20 ms grid, so the plain median interval is quantized;
    averaging the intervals within 15% of the median gives a smoother BPM (missed and extra beats drop out)."""
    iv = np.diff(np.asarray(beats, float))
    if len(iv) < 2:
        return 0.0, 0.0
    med = float(np.median(iv))
    good = iv[np.abs(iv - med) < 0.15 * med]
    return 60 / float(good.mean()), float(np.std(iv) / np.mean(iv))


def meter(beats, downs):
    """Beats per bar: median number of beats between consecutive downbeats (0 if fewer than 2 downbeats)."""
    b = np.asarray(beats, float)
    per_bar = [int(np.sum((b >= a - 1e-3) & (b < c - 1e-3))) for a, c in zip(downs[:-1], downs[1:])]
    return int(np.median(per_bar)) if per_bar else 0


def model(device="cpu"):
    if device not in _model:
        if not os.path.exists(CKPT):
            raise SystemExit(f"checkpoint missing: {CKPT}\nrun: python fetch_tools.py")
        from beat_this.inference import Audio2Beats  # heavy import (torch), only when needed
        _model[device] = Audio2Beats(checkpoint_path=CKPT, device=device, dbn=False)  # dbn needs madmom: not used
    return _model[device]


def grid(signal, sr, octave=None, device="cpu"):
    """Beat grid dict. octave='double' inserts a beat halfway between beats; 'half' keeps every second beat,
    starting at the first downbeat. Tempo-octave errors cannot be told apart from the audio alone, so both are offered."""
    b, d = (np.asarray(x, float) for x in model(device)(signal, sr))
    if octave == "double" and len(b) > 1:
        b = np.sort(np.concatenate([b, (b[:-1] + b[1:]) / 2]))
    elif octave == "half" and len(b) > 1:
        first = int(np.argmin(np.abs(b - d[0]))) if len(d) else 0
        b = b[first % 2::2]
    bpm, cv = tempo(b)
    return dict(octave=octave or "model", bpm=round(bpm, 2),
                alt_bpm=dict(double=round(bpm * 2, 2), half=round(bpm / 2, 2)), cv=round(cv, 3),
                meter=meter(b, d), beats=[round(float(t), 4) for t in b], downbeats=[round(float(t), 4) for t in d])
