"""Regenerate assets/before-after.png (+ .ko.png) by running music-grid on a synthetic song.

    python analysis/before_after.py
Needs `python fetch_tools.py` to have been run. Left panel: what the two engines print on their own.
Right panel: the one table music-grid writes. Both are real output.
"""
import os
import pathlib
import sys
import tempfile

import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from music_grid import beats, chords, grid, synth  # noqa: E402

BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
W, M, PW = 1600, 20, 770
MONO = ["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"]
SANS = ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"]
HANGUL = ["C:/Windows/Fonts/NotoSansKR-VF.ttf", "malgun.ttf", "NotoSansCJK-Regular.ttc", "NanumGothic.ttf", "AppleSDGothicNeo.ttc"]

TEXT = {
    "en": ("Before", "After",
           "What the engines print on their own: Chordino writes a CSV of chord changes, Beat This! returns bare "
           "second-lists. Nothing says which beat is a bar start or which chord sounds on it.",
           "What music-grid writes for the same file: one row per beat with bar, beat-in-bar and the chord "
           "sounding there. BPM and meter on top."),
    "ko": ("전", "후",
           "엔진이 따로 내놓는 결과예요. Chordino는 코드가 바뀐 시각만 CSV로, Beat This!는 초 단위 숫자 목록만 줘요. "
           "어느 박이 마디의 첫 박인지, 그 박에 무슨 코드가 울리는지는 알 수 없어요.",
           "같은 파일에 music-grid가 쓰는 표예요. 박마다 한 줄에 마디 번호, 마디 안 박 번호, 그 박의 코드가 들어 있고 "
           "위에 BPM과 박자 수가 붙어요."),
}


def font(size, names):
    for n in names:
        try:
            f = ImageFont.truetype(n, size)
            if "NotoSansKR" in n:
                f.set_variation_by_name("Medium" if size >= 24 else "Regular")  # 가변 글꼴 기본은 Thin
            return f
        except OSError:
            pass
    return ImageFont.load_default()


def term(lines, title, h):
    f, lh = font(14, MONO), 20
    im = Image.new("RGB", (PW, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, PW, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, SANS), fill=DIM)
    for i, (t, c) in enumerate(lines):
        d.text((12, 34 + i * lh), t, font=f, fill=c)
    return im


def wrap(text, f, w, joiner=" "):
    words = text.split(" ")
    out, cur = [], ""
    for wd in words:
        if f.getlength((cur + joiner + wd).strip()) > w and cur:
            out.append(cur)
            cur = wd
        else:
            cur = (cur + joiner + wd).strip()
    return out + [cur]


def compose(before, after, lang, out):
    lb, la, cb, ca = TEXT[lang]
    cf, lf = font(17, HANGUL if lang == "ko" else SANS), font(26, HANGUL if lang == "ko" else SANS)
    caps = [wrap(c, cf, PW) for c in (cb, ca)]
    H = M + 44 + before.height + 14 + 24 * max(map(len, caps)) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip((before, after), (lb, la), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + p.height + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    img.save(out)
    print("wrote", out, img.size)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "demo.wav")
        s = synth.song(110, drums=True)
        sf.write(wav, s["audio"], s["sr"])
        os.chdir(tmp)  # so the CSV shows a short relative file name
        csv_lines = chords.raw("demo.wav").splitlines()
        b, d = beats.model()(s["audio"], s["sr"])
        g = grid.analyze("demo.wav")
        os.chdir(ROOT)
    n = 17
    before = [("$ sonic-annotator -d vamp:nnls-chroma:chordino:simplechord ...", DIM)]
    before += [(ln, FG) for ln in csv_lines[:7]] + [(f"... {len(csv_lines) - 7} more lines", DIM), ("", FG)]
    before += [("$ python -c \"print(beat_this(audio))\"", DIM),
               ("beats     " + str([round(float(x), 2) for x in b[:5]])[:-1] + ", ...]", FG),
               ("downbeats " + str([round(float(x), 2) for x in d[:3]])[:-1] + ", ...]", FG)]
    after = [("$ python -m music_grid demo.wav", DIM),
             (f"BPM {g['bpm']} | {g['meter']} beats per bar | {len(g['beats'])} beats | {len(g['chords'])} chord segments", GREEN)]
    after += [(f"{'time_s':>6} {'bar':>3} {'beat':>4} {'downbeat':>8}  chord", AMBER)]
    after += [(f"{r['time_s']:6.2f} {r['bar']:3} {r['beat']:4} {r['downbeat']:8}  {r['chord']}", FG) for r in g["rows"][:n - 3]]
    after += [(f"... {len(g['rows']) - (n - 3)} more rows", DIM)]
    h = 34 + n * 20 + 18
    for lang, name in (("en", "before-after.png"), ("ko", "before-after.ko.png")):
        compose(term(before, "raw engine output", h), term(after, "music-grid", h), lang, str(ROOT / "assets" / name))


if __name__ == "__main__":
    main()
