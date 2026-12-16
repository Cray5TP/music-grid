<p align="center"><img src="assets/hero.ko.png" alt="오디오 파일 하나에서 박, 마디, 코드가 한 표로. 합성곡 14곡에서 박 F-measure 0.95, 실측." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-191919?style=flat-square" alt="GPL-3.0"></a>
  <img src="https://img.shields.io/badge/python-3.12_tested-338ced?style=flat-square" alt="Python 3.12">
  <img src="https://img.shields.io/badge/tests-9_passing-00a888?style=flat-square" alt="테스트 9개 통과">
  <img src="https://img.shields.io/badge/runs_on-CPU-e76624?style=flat-square" alt="CPU 전용">
</p>

<h1 align="center">🎯 정답을 아는 합성곡에서<br>박 F-measure 0.95, 코드 정확도 97.9%.</h1>

<h3 align="center">명령 하나로 오디오 파일에서 박, 마디 첫 박, BPM, 코드를 뽑아 영상 편집에 쓰는 TSV/JSON 하나로 묶어요.<br>박 격자는 Beat This!, 코드는 Chordino, CPU만 써요. 제가 고른 음악이 아니라 생성한 14곡으로 쟀어요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🥁 0.95</h2><b>박 F-measure (±70 ms)</b><br><sub>드럼 있으면 0.96, 없으면 0.93</sub></td>
<td align="center" width="33%"><h2>🎼 97.9%</h2><b>코드 정확도 (시간 가중)</b><br><sub>E7, G7, C7까지 코드 이름이 전부 맞았어요</sub></td>
<td align="center" width="33%"><h2>⏱️ 4.7배</h2><b>CPU에서 실시간보다 빨라요</b><br><sub>오디오 265초를 56초에, GPU 없이</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-원리">⚙️ 동작 원리</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="템포별 박 F-measure, 드럼 있음·없음, 코드 정확도" width="100%"></p>

<p align="center"><img src="assets/flow.ko.gif" alt="재생 헤드가 파형을 지나며 박, 마디 번호, 코드 블록을 채워요" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

왼쪽은 같은 파일에 두 엔진이 따로 내놓는 결과, 오른쪽은 `python -m music_grid demo.wav`가 쓰는 표예요. `python analysis/before_after.py`로 다시 만들 수 있어요.

## 🤔 왜 만들었나요

노래에 맞춰 영상을 자르려면 박이 어디인지, 어느 박이 마디의 시작인지, 그때 무슨 코드가 울리는지 알아야 해요. Beat This!는 박과 마디 첫 박을, Chordino는 코드 변화를 주지만 서로를 몰라요. music-grid는 둘을 돌려서 합쳐요. 박마다 한 줄에 마디 번호, 마디 안 위치, 그 박에 울리는 코드가 들어가요.

| 출력 | 내용 |
|---|---|
| `song.grid.tsv` | 박마다 한 줄: `time_s  bar  beat  downbeat  chord` (bar 0 / beat 0 = 첫 마디 첫 박 앞의 못갖춘마디) |
| `song.grid.json` | BPM, 두 배·절반 BPM, 박자 수, 박, 마디 첫 박, 코드 구간 |
| `--octave double\|half` | 템포를 두 배 또는 절반으로 다시 읽어요 ([한계](#️-한계) 참고) |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="git clone, python fetch_tools.py, 데모 곡 만들기, python -m music_grid 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/music-grid
cd music-grid
pip install -r requirements.txt     # numpy, soundfile, Beat This! (torch가 같이 깔려요)
python fetch_tools.py               # sonic-annotator + Chordino(Windows)와 Beat This! 체크포인트
python -m music_grid song.wav       # 파일 옆에 song.grid.tsv, song.grid.json을 써요
```

타사 프로그램은 하나도 넣지 않았어요. `fetch_tools.py`가 필요한 것을 내려받고 바이너리는 SHA-256을 확인해요. Linux/macOS에서는 체크포인트만 받아요. `sonic-annotator`와 NNLS-Chroma Vamp 플러그인은 직접 설치하고, 못 찾으면 `SONIC_ANNOTATOR` / `MUSIC_GRID_VAMP`로 알려 주세요. `soundfile`은 wav, flac, ogg를 읽어요. 다른 형식은 먼저 바꿔 주세요 (`ffmpeg -i in.m4a out.wav`).

```sh
python -m music_grid.synth 110 demo.wav       # 생성한 테스트 곡 (C-G-Am-F, 드럼), 오디오 파일이 필요 없어요
python analysis/evaluate.py                    # 아래 정확도 표, analysis/results.json 저장
python -m pytest -q -p no:cacheprovider tests # 테스트 9개, 2개는 먼저 fetch_tools.py가 필요해요
```

## 📊 결과

`music_grid/synth.py`로 만든 14곡이라 박, 마디 첫 박, 코드가 모두 정확히 알려져 있어요. C-G-Am-F는 70, 90, 110, 128, 150 BPM, C-E7-Am-G7-C7-F는 90, 120 BPM이고, 각각 드럼 있는 것과 없는 것이 있어요 (드럼 없는 곡은 코드를 박마다 다시 쳐요). Beat This! `final0`을 CPU에서, Chordino 1.1을 sonic-annotator 1.7로 돌렸어요. Windows, Python 3.12, 2026-12-16 측정이에요.

- **박 F-measure 0.95** (±70 ms, 박 하나는 한 번만 짝지어요), 마디 첫 박 F-measure 0.91. 드럼 있으면 0.96, 없으면 0.93이에요.
- **14곡 중 13곡에서 BPM 오차 0.29% 이내.** 못 맞춘 곡은 드럼 없는 150 BPM 곡으로 75 BPM으로 읽었어요. `--octave double`을 주면 150.0 BPM, 박 F 0.985가 돼요.
- **코드 정확도 97.9%** (시간 가중). 14곡 모두 코드 순서가 맞았어요. 모자란 2%는 코드가 바뀌는 순간 근처인데, 더 쪼개서 보지는 않았어요.

<table><tr>
<td width="50%"><img src="assets/results.ko.png" alt="그림 1 템포별 박 F"><br><sub><b>그림 1</b> 템포별 박 F-measure. 드럼 없는 150 BPM 곡만 떨어져요 (0.65).</sub></td>
<td width="50%"><img src="assets/table.ko.png" alt="그림 2 곡별 결과"><br><sub><b>그림 2</b> 14곡의 모든 숫자. 주황색이 못 맞춘 한 곡이에요.</sub></td>
</tr></table>

같은 숫자와 만든 명령은 `analysis/results.json` (`python analysis/evaluate.py`)에 있어요. 곡이 합성이고 박자가 완벽하게 맞아서, 실제 녹음 점수가 아니라 "파이프라인이 제대로 이어졌고 깨끗한 입력에서 엔진이 동작한다"는 확인으로 읽어 주세요.

## ⚙️ 동작 원리

- **박:** Beat This! (ISMIR 2024)가 오디오에서 박과 마디 첫 박 시각을 내요. BPM은 간격 중앙값의 ±15% 안 간격들의 평균이라, 모델의 20 ms 격자 계단이 사라져요.
- **코드:** `sonic-annotator`가 Chordino 플러그인(`vamp:nnls-chroma:chordino:simplechord`)을 돌려요. 0.3초보다 짧은 코드는 버리고 같은 코드가 이어지면 합쳐요.
- **합치기:** Chordino가 코드 변화를 조금 늦게 알려서, 박마다 그 박보다 4분의 1박 뒤의 코드를 읽어요.
- **채점:** `music_grid/metrics.py`에 박 F-measure와 시간 가중 코드 정확도가 있어요 (슬래시 코드는 베이스음을 빼고 비교해요). mir_eval은 필요 없어요.

## 🛠️ 설정

- `--min-chord 0.5`는 짧은 코드를 더 버려요. torch에 CUDA가 있으면 `--device cuda`도 돼요 (여기서는 안 써 봤어요).
- `MUSIC_GRID_TOOLS`, `MUSIC_GRID_VAMP`, `MUSIC_GRID_CKPT`, `SONIC_ANNOTATOR`로 다른 위치의 도구와 체크포인트를 가리켜요.

## ⚠️ 한계

- **합성곡만 쟀어요.** 공유할 수 있는 정답 주석이 없어서 실제 녹음은 채점하지 않았어요. 실제 음악에서는 더 낮게 나올 거예요.
- **템포 옥타브 오류.** 드럼 없는 150 BPM 곡이 절반 속도로 나왔어요. 템포만으로는 어느 쪽이 맞는지 알 수 없어서 JSON에 `alt_bpm`을 담고 `--octave`로 고르게 했어요.
- **끝부분.** 마지막 코드 뒤에 모델이 박을 두 개 더 셌어요 (정답 32박·8마디에 34박·9마디). 여기서는 F-measure가 0.03쯤 깎여요. Chordino는 끝에 짧은 `N`(코드 없음) 구간을 붙여요.
- **코드 종류.** Chordino는 3화음, 7화음, 슬래시 코드를 내는데, 저는 3화음과 도미넌트 7만 시험했어요. 코드 이름은 Chordino가 정한 그대로예요.
- **Windows 바이너리는 제3자 빌드예요.** NNLS-Chroma 소스를 빌드한 것이고 SHA-256으로 고정했어요. 공식 내려받기 서버가 오늘 제 네트워크에서 열리지 않았어요.
- **시험하지 않은 것:** 깨끗한 환경에서 `requirements.txt` 설치, Linux/macOS, `--device cuda`, 4/4가 아닌 음악.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 주시고, 실제 노래에서 틀리는 곳을 알려 주세요.

## 📄 라이선스

GPL-3.0 ([LICENSE](LICENSE) 참고). GPL 도구(sonic-annotator, Chordino)를 별도 프로그램으로 실행해요. 타사 라이선스와 출처, Beat This! 모델 정보는 [CREDITS.ko.md](CREDITS.ko.md)에 있어요.
