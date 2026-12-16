# 출처와 타사 라이선스

[English](CREDITS.md)

music-grid는 GPL-3.0이에요 ([LICENSE](LICENSE) 참고). 타사 바이너리와 모델 가중치는 하나도 넣지 않았어요. `python fetch_tools.py`가 내려받고, 각각 자기 라이선스를 따라요.

| 구성 요소 | 설명 | 라이선스 | 출처 |
|---|---|---|---|
| **Beat This!** (코드) | 박·마디 첫 박 추적기, ISMIR 2024, Foscarin, Schlüter, Widmer (JKU Linz) | MIT | https://github.com/CPJKU/beat_this |
| **Beat This! 모델 가중치** (`final0`, 78 MB) | 학습된 체크포인트, `fetch_tools.py`가 저자 서버에서 내려받아요 | MIT. 원 저장소 README에 "코드와 공개된 모델 가중치는 MIT 라이선스로 공개한다"고 적혀 있어요. 같은 README가 학습 파일 일부는 저작권이 있거나 제한적인 Creative Commons 라이선스이니 내 용도에 영향이 있는지는 사용자가 판단해야 한다고 덧붙여요. | https://github.com/CPJKU/beat_this#license |
| **sonic-annotator 1.7** | Vamp 플러그인을 돌리는 명령줄 프로그램, Chris Cannam 외, 런던 퀸메리대 | GPL v2 (COPYING 파일) | https://github.com/sonic-visualiser/sonic-annotator |
| **NNLS-Chroma / Chordino 1.1** | 크로마·코드 추정 Vamp 플러그인, Matthias Mauch | GPL v2 (저장소 라이선스) | https://github.com/c4dm/nnls-chroma |
| NNLS-Chroma 1.1 Windows 빌드 | `fetch_tools.py`가 받는 `nnls-chroma.dll` (SHA-256 고정) | GPL v2 | https://github.com/jotapemj/nnls-chroma-win64 |
| PyTorch, NumPy, SoundFile | pip로 깔리는 실행 라이브러리 | BSD 계열 | 각 사이트 |
| Inter, JetBrains Mono, Noto Sans KR | README 그림을 그릴 때 쓴 글꼴. 렌더할 때 Google Fonts에서 불러오고 저장소에는 없어요 | SIL OFL 1.1 | https://fonts.google.com |

엔진을 쓰면 논문을 인용해 주세요.

- F. Foscarin, J. Schlüter, G. Widmer. *Beat This! Accurate Beat Tracking Without DBN Postprocessing.* ISMIR 2024.
- M. Mauch, S. Dixon. *Approximate Note Transcription for the Improved Identification of Difficult Chords.* ISMIR 2010.
- C. Cannam 외. *Linked Data And You: Bringing music research software into the Semantic Web.* Journal of New Music Research.

테스트 오디오는 모두 `music_grid/synth.py`가 실행할 때 만들어요. 녹음, 샘플, 타사 미디어는 들어 있지 않아요.

박 추적과 코드 병합 코드는 작성자의 스크립트를 다시 썼어요. Beat This! 호출과 Chordino 명령줄은 각 프로젝트의 문서화된 사용법을 따라요.
