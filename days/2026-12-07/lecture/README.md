# 2026-12-07 수업 실습 — 멀티모달 1일차 : 컴퓨터 비전 · PIL · CNN 합성곱 · stride · 패딩 · 풀링 · ResNet-50 vs ViT 이미지 분류

| 파일 | 내용 |
|---|---|
| `PIL 라이브러리 실습.ipynb` | 수업 필기 원본 — PIL 로 이미지 두 장 열기 (Colab 경로 · 출력 없음) |
| `CNN_실습1.ipynb` | 수업 필기 원본 — 넘파이 이중 for 문으로 2차원 합성곱 함수 구현 |
| `CNN_실습2.ipynb` | 수업 필기 원본 — `pipeline("image-classification")` 으로 ResNet-50 · ViT 분류 (Windows 실행본) |
| [`pil_image_basics.ipynb`](./pil_image_basics.ipynb) | 교재 p.3~7 · PIL 필기 정리 · 실행본 — 컴퓨터 비전 분야 → **이미지 = 숫자 배열**(픽셀 · 채널 · 흑백 공식) → PIL 속성 → `size`(W, H) vs `shape`(H, W, C) vs (C, H, W) → `resize` vs `thumbnail` → 색상 모드 |
| [`cnn_convolution_from_scratch.ipynb`](./cnn_convolution_from_scratch.ipynb) | 교재 p.8~24 · 실습1 정리 · 실행본 — 필기 합성곱 함수 → scipy · PyTorch 와 대조(**교차 상관**) → 교재 예제 p.11 · stride p.16 · 3차원 p.18 · 패딩 p.23 · 풀링 p.24 를 직접 구현해 숫자 확인 → Sobel · 흐림 · 선명 필터를 사진에 |
| [`image_classification_resnet_vit.ipynb`](./image_classification_resnet_vit.ipynb) | 실습2 정리 · 실행본 — 필기 코드 실행 · 수업 결과와 비교 → pipeline 내부(전처리 → 모델 → softmax) → **두 모델이 실제로 보는 224×224** → 크기 · 속도 · 구조 → 1000 개 클래스의 한계 → **ResNet-50 첫 층 필터 · 특징 맵**(교재 p.12 · p.21) → 변형 사진 비교 실험 |
| `cat.jpg` · `goods.png` | 실습 이미지 (680×448 고양이 · 537×465 줄무늬 긴팔 티셔츠) |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 6개 (교재 예제 숫자 · 실제 실행 결과로 그림) |

교재 PDF 는 올리지 않았다. 수업에서 쓴 **인물 사진(`Lenna.png` · `rm.jpg` · `pedestrian.jpg`)은 공개 저장소에 올리지 않았고**, 정리 노트는 같은 코드를 `cat.jpg` · `goods.png` 로 실행했다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 (세 노트북 모두 CPU 에서 끝까지 실행 · 오류 0) |
| `# 📼` | 수업 필기의 출력을 옮겨 적은 값 — `image_classification_resnet_vit.ipynb` §4 에서 수업 결과와 비교할 때만 사용 |
| `📝` | 필기 · 교재에서 고친 부분 · 보충 |

## 실행 방법
1. `pip install pillow numpy matplotlib scipy torch transformers`
2. 노트북과 같은 폴더에 `cat.jpg` · `goods.png` → 위에서부터 실행 (`image_classification_resnet_vit.ipynb` 는 첫 실행 때 ResNet-50 약 100MB · ViT 약 350MB 를 내려받는다)
3. 정리 환경 : CPU 2코어 · `Pillow 12.3` · `numpy 2.5` · `torch 2.15` · `transformers 5.23`

## 결과 요약
| 실습 | 결과 |
|---|---|
| 이미지 = 숫자 | `cat.jpg` : PIL `size` (680, 448) = (너비, 높이) · 넘파이 (448, 680, 3) · 눈 근처 (140, 390) 픽셀 [122, 118, 93] → 흑백 116 |
| 크기 조절 | `resize((224, 224))` 비율 1.52 → 1.00 (찌그러짐) · `thumbnail` · 비율 계산은 (224, 148) · 새 이미지는 `filename` · `format` 없음 |
| 필기 합성곱 함수 | `[[-4,-3,2],[1,-4,0],[-1,-2,1]]` = scipy `correlate2d` = PyTorch `conv2d` ≠ `convolve2d`(필터를 뒤집어 부호 반대) |
| 교재 예제 | p.11 `[[6,7],[10,8]]` · p.16 stride 2 `[[1,1],[1,1]]` · p.23 패딩 1 → 4×4 (패딩 없으면 2×2) · p.24 max `[[2,3],[4,2]]` — 모두 직접 구현 · PyTorch 와 일치 |
| 풀링 | 튀는 값 20 → max 풀링 20 그대로 · avg 5.75 (노이즈 '제거' 아님) · 2×2 창 안의 위치 이동에는 결과 같음 |
| 필터를 사진에 | Sobel 세로 결과의 절댓값 평균 : 테두리 열 797 vs 안쪽 30 — **0 패딩이 만든 가짜 윤곽선** · reflect 패딩이면 0 |
| 수업 결과 재현 | ResNet-50 tabby 0.9050 · sweatshirt 0.9532 / ViT tabby 0.6952 · sweatshirt 0.5329 — 수업과 1위 같음 · 점수 차이 ≤ 0.0004 |
| 모델 비교 | ResNet-50 25.6M · Conv2d 53개 · 83 ms / ViT 86.6M · Conv2d 1개(16×16 조각 자르기) · 224 ms · 토큰 (197, 768) |
| 전처리 | ResNet : 짧은 변 256 → 가운데 224 자르기 · 평균/표준편차 ImageNet / ViT : 224×224 로 누름 · 0.5/0.5 |
| 특징 맵 | conv1 필터 (64, 3, 7, 7) → (64, 112, 112) → 단계별 (256, 56, 56) … (2048, 7, 7) → 평균 풀링 2048 → 1000 |
| 변형 사진 | 좌우 반전 · 흑백은 대부분 유지 · 옷 90도 회전은 둘 다 틀림(grille · pencil box) · 고양이 32×32 는 둘 다 Egyptian cat |
