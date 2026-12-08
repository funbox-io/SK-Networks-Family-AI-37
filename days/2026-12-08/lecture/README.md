# 2026-12-08 수업 실습 — 멀티모달 2일차 : 풀링 · 완전 연결 계층 · 활성화 함수 · 대표 분류 모델 · YOLO26 객체 탐지 · BLIP 캡셔닝 · ViT 임베딩 · CLIP 제로샷

| 파일 | 내용 |
|---|---|
| `CNN_실습1.ipynb` | 수업 필기 원본 (오늘 다시 받은 버전) — 합성곱 함수. 코드 · 결과가 [Day 063](../../2026-12-07/lecture/) 과 같아 정리는 Day 063 노트 |
| `CNN_실습2.ipynb` | 수업 필기 원본 — Day 063 에 올린 파일과 같음 (ResNet · ViT 분류) |
| `CNN_실습3.ipynb` | 수업 필기 원본 — YOLO26 객체 탐지 (📝 사람이 나오는 사진 출력 2개는 지우고 올림) |
| `CNN_실습4.ipynb` | 수업 필기 원본 — BLIP 이미지 캡셔닝 |
| `CNN_실습5.ipynb` · `CNN_실습5_1.ipynb` | 수업 필기 원본 (내 필기 · 강사 버전) — ViT 분류 · 이미지 임베딩 · 코사인 유사도 |
| `CNN_실습6.ipynb` | 수업 필기 원본 — CLIP 제로샷 분류 |
| [`cnn_fc_activation_models.ipynb`](./cnn_fc_activation_models.ipynb) | 교재 p.25~34 — 풀링 실습(PyTorch) → fc 층 `y = Wx + b` → 활성화 함수 · 기울기 → sigmoid 임계값 → **softmax 교재 예제 확인** → CNN 조립 → **대표 모델 6개 파라미터 · 계산량 · 정확도** → VGG16 구조 확인 → **지름길(shortcut) 학습 실험** |
| [`yolo26_object_detection.ipynb`](./yolo26_object_detection.ipynb) | 교재 p.35~37 · 실습3 — YOLO26 탐지 → 상자 좌표 · 신뢰도 꺼내기 → **`plot()` 의 BGR 색 순서** → conf 임계값 → 수업 사진 결과(글자 · 상자 위치만) → **YOLO26 NMS 모드 vs YOLO11** → COCO 80 클래스 |
| [`image_captioning_blip.ipynb`](./image_captioning_blip.ipynb) | 교재 p.38~41 · 실습4 — BLIP 구조(ViT 인코더 + 트랜스포머 디코더) → 캡션 · 시작 문구 → 수업 사진 캡션 비교 → **단어를 하나씩 고르는 과정** → greedy vs beam |
| [`vit_embedding_similarity.ipynb`](./vit_embedding_similarity.ipynb) | 교재 p.42~46 · 실습5 / 5_1 — ViT 분류 → 조각 196 · [CLS] · 위치 · 헤드 12 를 텐서로 확인 → **층별 어텐션 지도** → **`pool=True` 가 무작위인 이유** → 고친 임베딩으로 유사도 표 |
| [`clip_zero_shot.ipynb`](./clip_zero_shot.ipynb) | 교재 p.47~51 · 실습6 — CLIP 구조 → 제로샷 분류 → **템플릿 이중 포장** → **점수 = 후보끼리의 softmax** → N×N 유사도 표(교재 p.49) → 한국어 라벨 |
| `cat.jpg` · `goods.png` · `dog1.png` · `dog2.png` | 실습 이미지 — `dog1.png` · `dog2.png` 는 수업 노트북 출력에 들어 있던 그림을 꺼낸 것 (원본 jpg 를 받지 못함) |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 6개 (교재 예제 숫자 · 실제 실행 결과로 그림) |

교재 PDF 는 올리지 않았다. 수업 사진 중 **사람이 나오는 사진(`pedestrian.jpg` · `drinkers.jpg` · 인물 사진)은 올리지 않았고**, 같은 코드를 위 이미지로 실행했다. 수업 사진의 결과는 글자 · 상자 위치로만 비교했다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 (다섯 노트북 모두 CPU 에서 끝까지 실행 · 오류 0) |
| `📼` | 수업 필기의 출력을 옮겨 적은 값 (비교용) |
| `📝` | 필기 · 교재에서 고친 부분 · 보충 |

## 실행 방법
1. `pip install torch torchvision transformers ultralytics huggingface_hub pillow matplotlib numpy`
2. 노트북과 같은 폴더에 이미지 4장 → 위에서부터 실행. 첫 실행 때 내려받는 모델 : YOLO26n · YOLO11n 각 약 5MB · BLIP 약 1GB · ViT 약 350MB · CLIP ViT-L/14 약 1.7GB
3. 정리 환경 : CPU 2코어 · 메모리 8GB · `torch 2.15` · `torchvision 0.29` · `transformers 5.23` · `ultralytics 8.4.230`

## 결과 요약
| 실습 | 결과 |
|---|---|
| softmax (교재 p.29) | `[1.3, 5.1, 2.2, 0.7, 1.1]` → `[0.0202, 0.9025, 0.0497, 0.0111, 0.0165]` — 교재 `[0.02, 0.90, 0.05, 0.01, 0.02]` 와 같음 |
| VGG16 (교재 p.30) | Conv 13 · MaxPool 5 · Linear 3 일치 · 1억 3,836만 개 중 **89% 가 fc 3층** (첫 fc 하나가 1억 276만) |
| 대표 모델 (torchvision) | VGG16 138.4M · 71.6% / ResNet-50 25.6M · 76.1% / MobileNetV3-L 5.5M · 74.0% / EfficientNet-B0 5.3M · 77.7% / ViT-B/16 86.6M · 81.1% |
| 지름길 실험 (교재 p.31) | 50층 일반 : 맨 앞 기울기 10⁻²¹ · 손실 0.693 · 50.0% / 50층 잔차 : 99.8% · 20층 일반 69.1% vs 잔차 100% |
| YOLO26n (실습3) | 이어 붙인 장면 : cat 0.92 · dog 0.85 · **두 번째 강아지 → teddy bear 0.79** · 셔츠는 못 잡음 (따로 넣으면 tie 0.74) · 수업 사진은 수업과 같은 결과 |
| YOLO 색 · 모드 | `plot()` 픽셀 [142 159 178] = 원본 [178 159 142] 의 역순(BGR) · 기본 `predict()` 는 YOLO26 도 **NMS 사용** — `nms=False` 로 NMS 없는 머리 |
| BLIP (실습4) | 수업 사진 캡션 2개 **글자까지 같음** · 'a cat laying on the floor looking up' · 셔츠 'a black and white striped shirt with a pocket' · ViT 86.1M + 디코더 137.9M |
| ViT (실습5) | 토큰 (197, 768) · 헤드 12 × 64 · 고양이 0.6953 수업과 같음 · 마지막 층 [CLS] 어텐션의 19~38% 가 배경 5조각에 몰림 |
| ViT 임베딩 | `pool=True` 는 **무작위 pooler** → 실행마다 유사도가 다름 (cat-dog1 0.14 · 0.22) · 고친 [CLS] : cat-dog1 0.224 · cat-dog2 0.160 · dog1-dog2 0.795 |
| CLIP (실습6) | 고양이 0.996 · 개 0.998 / 0.997 · 셔츠 1.000 · 고양이 사진에 엉뚱한 후보만 주면 'a car' 0.855 · N×N 표 대각선이 행마다 최대(평균 0.254 vs 0.124) |
