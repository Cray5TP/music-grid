<p align="center"><img src="assets/hero.png" alt="One audio file in, beats, bars and chords out as one table. Beat F-measure 0.95 on 14 synthetic songs, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-191919?style=flat-square" alt="GPL-3.0"></a>
  <img src="https://img.shields.io/badge/python-3.12_tested-338ced?style=flat-square" alt="Python 3.12">
  <img src="https://img.shields.io/badge/tests-9_passing-00a888?style=flat-square" alt="9 tests passing">
  <img src="https://img.shields.io/badge/runs_on-CPU-e76624?style=flat-square" alt="CPU only">
</p>

<h1 align="center">🎯 Beat F-measure 0.95 and 97.9% chord accuracy<br>on synthetic songs with known answers.</h1>

<h3 align="center">One command turns an audio file into beats, downbeats, BPM and chords in a single TSV/JSON you can cut video to.<br>Beat This! for the grid, Chordino for the chords, CPU only. Measured on 14 generated songs, not on music I picked.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🥁 0.95</h2><b>beat F-measure (±70 ms)</b><br><sub>0.96 with drums, 0.93 without</sub></td>
<td align="center" width="33%"><h2>🎼 97.9%</h2><b>chord accuracy, time-weighted</b><br><sub>every chord label right, including E7, G7, C7</sub></td>
<td align="center" width="33%"><h2>⏱️ 4.7x</h2><b>faster than real time on CPU</b><br><sub>265 s of audio in 56 s, no GPU</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#%EF%B8%8F-limits">⚠️ Limits</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Beat F-measure by tempo, with and without drums, plus chord accuracy" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="A playhead sweeps a waveform and fills in beats, bar numbers and chord blocks" width="88%"></p>

## 🌱 New here?

To cut a video to a song you need three things: where the beats fall, which beat starts each bar, and what chord is playing. Finding them by ear is slow. music-grid listens to an audio file and writes one simple table, a row per beat with its bar number and the chord, which you can open in a spreadsheet or feed to an editing script. It is for video editors and music-minded programmers. Under the hood it joins two free analysis programs. The headline "0.95" is a score from 0 to 1 for how well the beats it found match the true beats (1 is perfect), and "97.9%" is the share of the song's time in which it named the right chord. Both were measured on 14 computer-made songs where the right answers are known, so real recordings will likely score lower.

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: what the two engines print on their own for the same file. Right: the table `python -m music_grid demo.wav` writes. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

To cut a video to a song you need to know where the beats are, which beat starts a bar, and what chord is playing. Beat This! gives you beats and downbeats, Chordino gives you chord changes, and neither knows about the other. music-grid runs both and joins them: one row per beat, with its bar number, its place in the bar and the chord sounding there.

| Output | What it is |
|---|---|
| `song.grid.tsv` | one row per beat: `time_s  bar  beat  downbeat  chord` (bar 0 / beat 0 = pickup before the first downbeat) |
| `song.grid.json` | BPM, double/half BPM, meter, beats, downbeats, chord segments |
| `--octave double\|half` | re-reads the tempo at twice or half speed (see [Limits](#️-limits)) |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="git clone, python fetch_tools.py, a demo song, python -m music_grid with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/music-grid
cd music-grid
pip install -r requirements.txt     # numpy, soundfile, Beat This! (installs torch)
python fetch_tools.py               # sonic-annotator + Chordino (Windows) and the Beat This! checkpoint
python -m music_grid song.wav       # writes song.grid.tsv and song.grid.json next to the file
```

Nothing third-party is bundled: `fetch_tools.py` downloads the pieces and checks SHA-256 for the binaries. On Linux/macOS it only fetches the checkpoint; install `sonic-annotator` and the NNLS-Chroma Vamp plugin yourself and set `SONIC_ANNOTATOR` / `MUSIC_GRID_VAMP` if they are not found. `soundfile` reads wav, flac and ogg; convert anything else first (`ffmpeg -i in.m4a out.wav`).

```sh
python -m music_grid.synth 110 demo.wav       # a generated test song (C-G-Am-F, drums), no audio files needed
python analysis/evaluate.py                    # the accuracy table below, writes analysis/results.json
python -m pytest -q -p no:cacheprovider tests # 9 tests; 2 need fetch_tools.py first
```

## 📊 Results

14 songs generated by `music_grid/synth.py`, so every beat, downbeat and chord is known exactly: C-G-Am-F at 70, 90, 110, 128 and 150 BPM, and C-E7-Am-G7-C7-F at 90 and 120 BPM, each with and without drums (the drumless version re-strikes the chord on every beat). Beat This! `final0` on CPU, Chordino 1.1 through sonic-annotator 1.7, Windows, Python 3.12, 2026-12-16.

- **Beat F-measure 0.95** (±70 ms, each beat matched once), downbeat F-measure 0.91. With drums 0.96, without 0.93.
- **BPM within 0.29% on 13 of 14 songs.** The miss is the 150 BPM drumless song, read at 75 BPM; `--octave double` gives 150.0 BPM and beat F 0.985.
- **Chord accuracy 97.9%**, time-weighted, and the chord sequence was correct on all 14 songs. The missing 2% is time around chord changes; I did not break it down further.

**How to read the numbers:** the F-measure runs from 0 to 1 and higher is better: it is high only when the tool both finds the real beats and does not add false ones. 0.95 is very good; around 0.5 would be poor. A beat counts as right when it lands within 70 ms of the true beat (about two video frames). Chord accuracy is better when higher, and 97.9% means the chord was right for almost the whole song. "4.7x faster than real time" means a 4-minute song is analysed in about 51 seconds. The one weak result (0.65 for the drumless 150 BPM song) is the half-speed mistake described in Limits, which `--octave double` fixes.

<table><tr>
<td width="50%"><img src="assets/results.png" alt="Fig. 1 beat F by tempo"><br><sub><b>Fig. 1</b> Beat F-measure by tempo. Only the 150 BPM drumless song drops (0.65).</sub></td>
<td width="50%"><img src="assets/table.png" alt="Fig. 2 every song"><br><sub><b>Fig. 2</b> All 14 songs with every number. Orange marks the one miss.</sub></td>
</tr></table>

The same numbers, with the commands that produced them, are in `analysis/results.json` (`python analysis/evaluate.py`). These songs are synthetic and perfectly in time: read them as "the pipeline is wired correctly and the engines work on clean input", not as a score for real recordings.

## ⚙️ How it works

- **Beats:** Beat This! (ISMIR 2024) returns beat and downbeat times from the audio. BPM is the mean of the intervals within 15% of the median, which removes the 20 ms grid steps of the model.
- **Chords:** `sonic-annotator` runs the Chordino plugin (`vamp:nnls-chroma:chordino:simplechord`). Chords shorter than 0.3 s are dropped and equal neighbours are merged.
- **Merge:** each beat reads the chord at a quarter beat after it, because Chordino reports a change slightly late.
- **Scoring:** `music_grid/metrics.py` has the beat F-measure and the time-weighted chord accuracy (slash chords compare without the bass note). No mir_eval needed.

## 🛠️ Customize

- `--min-chord 0.5` drops more short chords; `--device cuda` works if your torch has CUDA (not tested here).
- `MUSIC_GRID_TOOLS`, `MUSIC_GRID_VAMP`, `MUSIC_GRID_CKPT`, `SONIC_ANNOTATOR` point at tools and the checkpoint elsewhere.

## ⚠️ Limits

- **Synthetic songs only.** No real recordings were scored, because I have no ground-truth annotations I may share. Expect lower numbers on real music.
- **Tempo octave errors.** The drumless 150 BPM song came out at half speed. Tempo alone cannot say which is right, so the JSON carries `alt_bpm` and you choose `--octave`.
- **The tail.** After the last chord the model kept counting two more beats (34 beats and 9 downbeats for 32 and 8 true), which costs about 0.03 of F-measure here. Chordino ends with a short `N` (no chord) segment.
- **Chord vocabulary.** Chordino reports triads, sevenths and slash chords; I only tested triads and dominant sevenths. Chord labels are Chordino's.
- **Windows binaries come from a third-party build** of the NNLS-Chroma source (pinned by SHA-256); the official download server was unreachable from my network today.
- **I did not test** installing `requirements.txt` into a clean environment, Linux/macOS, `--device cuda`, or non-4/4 music.

## 📖 Words used here

- **Beat / downbeat / bar / meter / pickup:** a beat is one steady pulse you tap your foot to. A bar is a group of beats (4/4 means 4 per bar), the downbeat is the first beat of a bar, and a pickup is the short lead-in before the first downbeat.
- **BPM / double-half (octave) error:** beats per minute, the tempo. A tool may read a song at twice or half the real tempo because both feel plausible; `--octave` lets you choose.
- **Chord / triad / seventh / slash chord:** a chord is several notes played together. A triad has three notes, a seventh chord adds a fourth, and a slash chord such as C/E names a different lowest note. `E7`, `G7` and `C7` are seventh chords; `N` means no chord.
- **Beat This! / Chordino / sonic-annotator / NNLS-Chroma / Vamp plugin:** free tools it uses. Beat This! is an AI model that finds beats, Chordino finds chords, sonic-annotator is the program that runs Chordino, and a Vamp plugin is an add-on for audio analysis programs.
- **Checkpoint / model:** the saved learned settings of an AI model; `fetch_tools.py` downloads the Beat This! checkpoint.
- **TSV / JSON:** two plain text formats: TSV is a table with tab-separated columns, JSON is nested data that programs read easily.
- **F-measure:** the score described above. "±70 ms" is the tolerance, and "each beat matched once" means one true beat cannot be claimed twice.
- **Time-weighted accuracy:** accuracy counted by how many seconds the answer was right, not by how many chord changes.
- **Synthetic songs / ground truth:** songs generated by code so the correct beats and chords are known for sure, and that known correct answer.
- **Drumless:** a version without drums, which is harder for beat finding.
- **CPU / GPU / CUDA / torch:** the main processor, the graphics card, NVIDIA's way of using it, and the AI library (PyTorch) the beat model runs on.
- **Real time (4.7x):** the speed compared with the song's own length.
- **SHA-256:** a fingerprint of a file used to check that the download is exactly the expected one.
- **WAV / FLAC / OGG / ffmpeg / soundfile:** audio file types, a conversion tool, and the Python library that reads them.
- **ms / s:** milliseconds (a thousandth of a second) and seconds.
- **ISMIR / mir_eval:** the music-research conference where Beat This! was published, and a scoring library that is not needed here.
- **Environment variable / pip / pytest:** a named setting such as `SONIC_ANNOTATOR`, the Python installer, and an automatic test runner.
- **GPL-3.0:** a licence that lets you use and change the code if you share your changes under the same terms.

## ⭐ If this helped

Star the repo so others find it, and tell me what real songs it gets wrong.

## 📄 License

GPL-3.0 (see [LICENSE](LICENSE)). It starts GPL tools (sonic-annotator, Chordino) as separate programs; third-party licenses and credits, including the Beat This! model, are in [CREDITS.md](CREDITS.md).
