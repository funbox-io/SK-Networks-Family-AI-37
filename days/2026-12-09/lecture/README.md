# 2026-12-09 수업 실습 — 생성 모델 : 분별 vs 생성 · GAN(DCGAN) · Stable Diffusion · BLIP 캡셔닝 · 검색 · VQA

| 파일 | 내용 |
|---|---|
| `GAN_실습.ipynb` | 수업 필기 원본 — DCGAN 으로 MNIST 숫자 생성 (Colab GPU 실행본 · 코드는 30에포크, 출력은 15에포크 기록) |
| `stable_diffusion.ipynb` | 수업 필기 원본 — SDXL-Turbo text-to-image · image-to-image (📝 사람 사진 입력 · 결과 출력 2개는 지우고 올림) |
| `blip_실습.ipynb` | 수업 필기 원본 — BLIP 캡셔닝 · 이미지-텍스트 검색 · VQA (📝 사람 사진 출력 3개는 지우고 올림) |
| [`gan_mnist_dcgan.ipynb`](./gan_mnist_dcgan.ipynb) | 자료 p.1~8 · 필기 `GAN_실습` — **분별 vs 생성 모델(PCA 로 2 / 6)** → 생성자 · 판별자 모양 확인 → 전처리 [-1, 1] → 생성자 단계에서 판별자가 안 바뀌는지 확인 → **30에포크 학습** → 손실 기준값(1.386 · 0.693) → **숫자 분류기로 2,000장 세기 · 가장 가까운 학습 이미지** → 잠재 공간 보간 → **원래 식 vs 필기 식 · 라벨 스무딩 비교** → GAN 개선 모델 표 |
| [`stable_diffusion_turbo.ipynb`](./stable_diffusion_turbo.ipynb) | 필기 `stable_diffusion` — 확산 개념 · 잡음 스케줄 → SD 부품 → 필기 SDXL-Turbo 셀(⏳) → 🧪 **sd-turbo** 로 CPU 재현 : 토큰(필기 prompt1 버그) → 권장 설정 6장 → **단계 수 × guidance** → negative_prompt · 시드 → **파이프라인 직접 쓰기 · 정방향 잡음** → **image-to-image strength** → `savefig` vs `save` |
| [`blip_retrieval_vqa.ipynb`](./blip_retrieval_vqa.ipynb) | 필기 `blip_실습` — BLIP 의 ITC · ITM · LM → 캡셔닝(시작 문구 · WordPiece 실수) → **ITM / ITC 검색** (필기 문장 · 6×6 표 · 임베딩 직접 계산) → **VQA** (`[DEC]` 토큰 · 개수 · 색 · 답 후보 점수) |
| `sd_lobster.jpg` · `sd_handbag.jpg` · `sd_fox.jpg` · `sd_coffee.jpg` · `sd_beer.jpg` · `sd_bicycle.jpg` | `stable_diffusion_turbo.ipynb` 가 sd-turbo 로 만든 512×512 그림 (시드 42) — `blip_retrieval_vqa.ipynb` 의 입력 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 (실제 실행 결과로 그림) · `class_sdxl_turbo_outputs.jpg` (수업 출력의 로브스터 · 핸드백) |

수업 자료 PDF(`생성망 모델 정리.pdf`)는 올리지 않았다. 수업의 사람 사진(`rm.jpg` · `drinkers.jpg` · `ai_사진.jpg`)도 올리지 않았고, 원본 노트북의 사람 사진 출력 5개(BLIP 3 · SD 2)는 지워서 올렸다. 대신 sd-turbo 로 **사람이 없는 그림**을 만들어 같은 코드를 돌렸고, 수업 결과는 글자 · 숫자로만 비교했다 (VQA 로 6장 모두 '사람이 있나?' → `no` 확인).

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 (세 노트북 모두 CPU 에서 끝까지 실행 · 오류 0) |
| `# 🧪` | 필기의 SDXL-Turbo(약 7GB · GPU) 대신, 같은 ADD 증류 방법의 **sd-turbo** 를 CPU 에서 실제로 돌린 결과 |
| `# ⏳` | 필기의 SDXL-Turbo 셀 — 정리 환경(CPU · 메모리 8GB)에서 실행하지 않음 (코드는 필기 그대로 · 고칠 점은 📝) |
| `# 📼` | 수업 시간(Colab)의 출력을 필기 원본에서 옮긴 값 (비교용) |
| `📝` | 필기 · 수업 자료에서 고친 부분 · 보충 |

## 실행 방법
1. `pip install torch torchvision scikit-learn diffusers transformers accelerate safetensors pillow matplotlib numpy`
2. 순서대로 실행 : `gan_mnist_dcgan` (MNIST 자동 다운로드 · 약 8분) → `stable_diffusion_turbo` (sd-turbo fp16 약 2.6GB · 약 8분 · `sd_*.jpg` 생성) → `blip_retrieval_vqa` (BLIP 3개 약 3.4GB · 약 4분). `sd_*.jpg` 는 함께 올렸으므로 BLIP 노트북만 따로 돌려도 된다
3. 정리 환경 : CPU 2코어 · 메모리 8GB · `torch 2.15` · `torchvision 0.29` · `diffusers 0.43` · `transformers 5.23` · `scikit-learn 1.9` · sd-turbo 는 CPU 에서 `bfloat16` (512×512 한 장 약 6초)

## 결과 요약
| 실습 | 결과 |
|---|---|
| 분별 vs 생성 (자료 p.1~2) | MNIST 2 / 6 → PCA 특성 · 로지스틱 회귀 정확도 **0.923** (경계만) · 클래스별 30차원 가우시안에서 뽑은 점 → **처음 보는 2 · 6 그림** |
| DCGAN 구조 | 생성자 1→4→7→14→28 (31만 2,256개) · 판별자 28→14→7→1 (3만 6,544개) · 생성자 단계 후 판별자 가중치 **0개** 변화 |
| 학습 30에포크 (CPU 단독 약 4분) | G 손실 1.53 → 1.27 · D 손실 0.86 → **1.05** (기준 1.386 쪽으로) · 마지막 D(x) 0.575 · D(G(z)) 0.324 / 📼 수업 15에포크 : G 3.56 → 1.47 · D 0.42 → 0.90 |
| 평가 | 분류기(테스트 0.9825)로 생성 2,000장 → 10개 숫자 모두 · 엔트로피 2.239 / 2.303 · **9 가 347장 · 1 은 108장**(진짜 약 210 · 220) · 가장 가까운 학습 이미지 거리 12.06 vs 테스트 9.01 → 베낀 것 아님 |
| 비교 실험 (8에포크) | 필기 설정 D(G(z)) 0.252 · 엔트로피 2.172 / 원래 식(minimax) 0.256 · 2.174 / 스무딩 없음 D(x) **0.714** · 2.156 — 이번 크기에선 셋 다 학습됨 · 수업 에포크 2(D(G(z)) ≈ 0.008)라면 원래 식 기울기는 약 120분의 1 |
| sd-turbo 부품 | UNet 865.9M · 텍스트 인코더 340.4M · VAE 83.7M · 잠재 (4, 64, 64) · 토큰 최대 77 · 필기 prompt1 토큰 **30 → 26** (안쪽 `prompt='` 제거) |
| 단계 × guidance | 1단계 · g 0 : 표준편차 52 · 채도 0.21 · 6.2초 (권장) / 20단계 · g 0 : 83 · 0.36 (과선명) / **20단계 · g 7.5 (필기)** : 102 · 0.41 · 40.4초 (과포화) |
| negative_prompt · 시드 | guidance 0 · 1 에서 negative_prompt 넣어도 **차이 0.0** · 2.0 부터 반영 · 같은 시드 차이 0.0 |
| 파이프라인 직접 | 텍스트 임베딩 (1, 77, 1024) · t = [999, 749, 499, 249] · 직접 쓴 반복 = 파이프라인 (**차이 0.0**) · 첫 단계 예상 완성본이 이미 여우 |
| image-to-image | 필기 설정 20단계 × 0.1 → 실제 **2단계** (t = 99, 49) · MAE 13.4 / 4단계 strength 0.25 · 0.5 · 0.75 · 1.0 → MAE 15.5 · 25.4 · 42.1 · 67.2 / 4 × 0.1 → 0단계 → 오류 |
| BLIP 캡셔닝 | 6장 모두 대상 맞힘 · `croissant` → **`croiso`** (WordPiece `cr` `##ois` 뒤 조각을 잘못 고름 · 길이 문제 아님) / 📼 수업 : 'a picture of a man with blonde hair' |
| ITM / ITC | 필기 문장(`people gathered …`) → 사람 없는 그림에서 0.00~0.02% · 맥주 two / three 개수만 다른 문장 둘 다 99.99% / 6×6 표 : ITM 대각선 ≥ 99.65% · 나머지 0.00% · ITC 대각선 0.52 vs 0.18 · 임베딩 직접 계산 = `use_itm_head=False` (차이 0) · 3.5초 vs 40초 / 📼 수업 최고 37.31% (50% 미만) |
| VQA | 30522 = 디코더 시작 토큰 `[DEC]` (토크나이저 사전 30522개 밖) · 맥주잔 **3** · 벽 brick · 계절 winter (후보 손실 0.10) · 사람 있나? → 6장 모두 no / 📼 수업 : smiling · shirt |
