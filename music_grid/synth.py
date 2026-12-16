"""Synthetic test songs with known beats, downbeats and chords (so accuracy can be measured exactly).

A chord is re-struck on every beat (louder on beat 1). With drums=True a kick (beats 1,3), snare (2,4)
and 8th-note hats are added. One chord per bar, 4/4, a short silent lead-in so the first beat is not at 0.
"""
import numpy as np

SR = 44100
LEAD = 0.5  # seconds of silence before the first beat
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

# label -> (bass note, upper notes), written the way a player would voice them
CHORDS = {
    "C": ("C3", ["C4", "E4", "G4"]), "G": ("G2", ["G3", "B3", "D4"]), "Am": ("A2", ["A3", "C4", "E4"]),
    "F": ("F2", ["F3", "A3", "C4"]), "E7": ("E3", ["E4", "G#4", "B4", "D5"]), "G7": ("G2", ["G3", "B3", "D4", "F4"]),
    "C7": ("C3", ["C4", "E4", "G4", "Bb4"]),
}
PROGRESSIONS = {"triads": ["C", "G", "Am", "F"] * 2, "sevenths": ["C", "E7", "Am", "G7", "C7", "F"]}


def midi(name):
    return 12 * (int(name[-1]) + 1) + NOTE[name[0]] + (1 if "#" in name else -1 if "b" in name[1:-1] else 0)


def _tone(m, dur, decay):
    f, t = 440 * 2 ** ((m - 69) / 12), np.arange(int(SR * dur)) / SR
    y = sum(0.6 ** k * np.sin(2 * np.pi * f * (k + 1) * t) for k in range(6))
    return y * np.exp(-decay * t) * np.minimum(1, t / 0.01)


def _add(y, x, t):
    s = int(t * SR)
    n = min(len(x), len(y) - s)
    if n > 0:
        y[s:s + n] += x[:n]


def _drums(rng):
    t = np.arange(int(0.25 * SR)) / SR
    kick = np.sin(2 * np.pi * (50 * t + 70 * (1 - np.exp(-30 * t)) / 30)) * np.exp(-14 * t)
    snare = (rng.standard_normal(len(t)) * 0.7 + np.sin(2 * np.pi * 190 * t)) * np.exp(-22 * t)
    hat = np.diff(rng.standard_normal(int(0.05 * SR) + 1)) * np.exp(-90 * np.arange(int(0.05 * SR)) / SR)
    return kick, snare, hat


def song(bpm, progression="triads", drums=True, seed=0):
    """Returns dict(audio, sr, beats, downbeats, chords=[[start, end, label]], bpm)."""
    rng = np.random.default_rng(seed)
    labels = PROGRESSIONS[progression]
    p = 60 / bpm
    n_beats = 4 * len(labels)
    y = np.zeros(int((LEAD + n_beats * p + 1.0) * SR))
    beats = [LEAD + i * p for i in range(n_beats)]
    kick, snare, hat = _drums(rng)
    for i, t in enumerate(beats):
        bass, up = CHORDS[labels[i // 4]]
        c = sum(_tone(midi(n), 1.6 * p, 3.0) for n in [bass] + up)
        _add(y, c / (np.abs(c).max() + 1e-9) * (0.5 if i % 4 == 0 else 0.32), t)
        if drums:
            _add(y, (kick if i % 2 == 0 else snare) * 0.9, t)
            _add(y, hat * 0.35, t)
            _add(y, hat * 0.2, t + p / 2)
    y = y / np.abs(y).max() * 0.8
    return dict(audio=y.astype(np.float32), sr=SR, bpm=bpm, beats=beats, downbeats=beats[::4],
                chords=[[LEAD + 4 * i * p, LEAD + 4 * (i + 1) * p, lab] for i, lab in enumerate(labels)])


if __name__ == "__main__":  # python -m music_grid.synth 110 demo.wav [--no-drums]
    import sys

    import soundfile as sf
    s = song(float(sys.argv[1]), drums="--no-drums" not in sys.argv)
    sf.write(sys.argv[2], s["audio"], s["sr"])
    print(f"wrote {sys.argv[2]}: {s['bpm']} BPM, chords {' '.join(c[2] for c in s['chords'])}")
