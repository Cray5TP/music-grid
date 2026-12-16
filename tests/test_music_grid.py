"""Offline tests. The two model/tool tests are skipped when `python fetch_tools.py` has not been run."""
import importlib.util
import os
import sys

import numpy as np
import pytest
import soundfile as sf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from music_grid import beats, chords, grid, metrics, synth  # noqa: E402


def test_synth_truth_is_consistent():
    s = synth.song(120, "triads", drums=False)
    assert np.allclose(np.diff(s["beats"]), 0.5)
    assert len(s["beats"]) == 32 and s["downbeats"] == s["beats"][::4]
    assert [c[2] for c in s["chords"]] == ["C", "G", "Am", "F"] * 2
    assert s["chords"][0][0] == s["beats"][0] and s["chords"][-1][1] == pytest.approx(s["beats"][-1] + 0.5)


def test_synth_drums_add_energy_on_the_beat():
    plain, drums = synth.song(120, drums=False), synth.song(120, drums=True)
    i = int(plain["beats"][1] * synth.SR)
    win = slice(i, i + 441)  # first 10 ms of beat 2
    assert np.abs(drums["audio"][win]).mean() > 1.5 * np.abs(plain["audio"][win]).mean()


def test_f_measure():
    ref = [1.0, 2.0, 3.0, 4.0]
    assert metrics.f_measure(ref, ref) == 1.0
    assert metrics.f_measure([1.03, 2.03, 3.03, 4.03], ref) == 1.0           # inside +-70 ms
    assert metrics.f_measure([1.2, 2.2, 3.2, 4.2], ref) == 0.0               # outside
    assert metrics.f_measure([1, 2, 3, 4, 5], ref) == pytest.approx(2 * 0.8 * 1 / 1.8)  # one extra beat
    assert metrics.f_measure([1.0, 1.01, 1.02], [1.0]) == pytest.approx(0.5)  # a beat can only be matched once


def test_chord_accuracy_and_normalisation():
    ref = [[0, 2, "C"], [2, 4, "G7"]]
    assert metrics.chord_accuracy([[0, 2, "C/E"], [2, 4, "G7"]], ref) == pytest.approx(1.0)
    assert metrics.chord_accuracy([[0, 2, "C"], [2, 4, "G"]], ref) == pytest.approx(0.5)
    assert metrics.chord_accuracy([[0, 2, "C"], [2, 4, "G"]], ref, root_only=True) == pytest.approx(1.0)


def test_tempo_and_meter():
    b = np.arange(0, 20, 0.5)
    bpm, cv = beats.tempo(b)
    assert bpm == pytest.approx(120) and cv == pytest.approx(0)
    assert beats.tempo(np.append(b, b[-1] + 1.5))[0] == pytest.approx(120)  # one missed beat does not move BPM
    assert beats.meter(b, b[::4]) == 4 and beats.meter(b, [0.0]) == 0


def test_parse_sonic_annotator_csv():
    text = '"x.wav",0.0,N\n"x.wav",0.5,C\n"x.wav",1.5,Dm\n"x.wav",1.6,C\n"x.wav",3.0,G\n'
    segs = chords.parse(text, dur=4.0)
    # the 0.1 s Dm is dropped (its time goes to the previous C), then the two C segments merge
    assert segs == [[0.0, 0.5, "N"], [0.5, 3.0, "C"], [3.0, 4.0, "G"]]


def test_rows_and_tsv(tmp_path):
    g = dict(bpm=120, beats=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0], downbeats=[1.0, 2.5])
    segs = [[0.0, 1.9, "C"], [1.9, 4.0, "G"]]
    r = grid.rows(g, segs)
    assert [(x["bar"], x["beat"]) for x in r] == [(0, 0), (1, 1), (1, 2), (1, 3), (2, 1), (2, 2)]
    assert [x["chord"] for x in r] == ["C", "C", "C", "G", "G", "G"]  # beat 2.0 reads the chord at 2.125
    grid.write(dict(g, rows=r, chords=segs), str(tmp_path / "t"))
    lines = (tmp_path / "t.tsv").read_text().splitlines()
    assert lines[0] == "time_s\tbar\tbeat\tdownbeat\tchord" and lines[2] == "1.000\t1\t1\t1\tC"


needs_models = pytest.mark.skipif(not (os.path.exists(beats.CKPT) and importlib.util.find_spec("beat_this")),
                                  reason="needs beat_this installed and python fetch_tools.py run")


@needs_models
def test_beats_on_synthetic_drums():
    s = synth.song(110, drums=True)
    g = beats.grid(s["audio"], s["sr"])
    assert abs(g["bpm"] - 110) < 2 and g["meter"] == 4
    assert metrics.f_measure(g["beats"], s["beats"]) > 0.9


@needs_models
def test_end_to_end_cli(tmp_path):
    try:
        chords.sonic_annotator()
    except SystemExit:
        pytest.skip("sonic-annotator missing")
    s = synth.song(100, drums=True)
    wav = str(tmp_path / "s.wav")
    sf.write(wav, s["audio"], s["sr"])
    grid.main([wav, "--out", str(tmp_path / "s")])
    rows = (tmp_path / "s.tsv").read_text().splitlines()[1:]
    assert len(rows) >= 30
    first_bars = {r.split("\t")[1]: r.split("\t")[4] for r in rows}
    assert [first_bars[k] for k in ("1", "2", "3", "4")] == ["C", "G", "Am", "F"]
