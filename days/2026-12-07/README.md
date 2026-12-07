---
day: 063
date: 2026-12-07
weekday: 월
week: 15
phase: LLM (초거대언어모델)
title: 멀티모달 1일차 — 컴퓨터 비전 · 이미지 = 숫자 배열 · PIL · CNN 합성곱(교차 상관) · stride · 3차원 합성곱 · 패딩 · 풀링 · 사전 학습 ResNet-50 vs ViT 이미지 분류 · 특징 맵
tags: python, multimodal, 멀티모달, computer-vision, 컴퓨터-비전, image-classification, object-detection, segmentation, pillow, PIL, Image.open, resize, thumbnail, numpy, pixel, rgb, grayscale, cnn, convolution, 합성곱, cross-correlation, filter, kernel, sobel, feature-map, 특징-맵, stride, padding, zero-padding, pooling, max-pooling, average-pooling, resnet-50, vit, vision-transformer, transformers, pipeline, image-processor, imagenet, pytorch
---

# Day 063 · 2026-12-07 (월)

`LLM (초거대언어모델)` · 15주차

> **한 줄 요약** — 멀티모달의 첫 단계로 **이미지를 숫자 배열**로 다루는 법(PIL · 넘파이)과 **CNN 의 합성곱 · stride · 패딩 · 풀링**을 배웠다. 필기의 이중 for 문 합성곱 함수에 stride · 패딩 · 3차원 · 풀링을 더해 구현하니 교재 예제(p.11 `[[6,7],[10,8]]` · p.16 · p.23 · p.24 `[[2,3],[4,2]]`)와 PyTorch 결과가 모두 같았고, 딥러닝의 '합성곱' 은 필터를 뒤집지 않는 **교차 상관**이라는 것도 확인했다. 실습2의 `pipeline` 분류는 CPU 에서 다시 돌려 수업과 같은 답(ResNet-50 tabby 0.905 · ViT 0.695)을 얻었고, ResNet-50 첫 층이 **학습으로 만든 7×7 필터 64개**와 고양이 사진의 특징 맵을 직접 꺼내 봤다. 교재의 '풀링 = 노이즈 제거' 는 max 풀링이 튀는 값을 **그대로 남기는** 것으로 바로잡았다.

📂 실습 노트북
- [`lecture/pil_image_basics.ipynb`](./lecture/pil_image_basics.ipynb) — 컴퓨터 비전 · 이미지 = 숫자 · PIL 속성 · 크기 조절 (교재 p.3~7, 필기 `PIL 라이브러리 실습`)
- [`lecture/cnn_convolution_from_scratch.ipynb`](./lecture/cnn_convolution_from_scratch.ipynb) — 합성곱 함수 · 교차 상관 · stride · 3차원 · 패딩 · 풀링 · 필터를 사진에 (교재 p.8~24, 필기 `CNN_실습1`)
- [`lecture/image_classification_resnet_vit.ipynb`](./lecture/image_classification_resnet_vit.ipynb) — ResNet-50 vs ViT 분류 · 전처리 · 특징 맵 · 학습한 필터 · 변형 사진 실험 (필기 `CNN_실습2`)

🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 6개** (교재 예제 숫자 · 실제 실행 결과로 그림) · 실습 이미지 [`cat.jpg`](./lecture/cat.jpg) · [`goods.png`](./lecture/goods.png)
📖 교재 → `27. 자연어-이미지 멀티모달` **p.1~24** (컴퓨터 비전 · 이미지 · PIL · CNN 구성 · 합성곱 계층 · 결과 크기 · stride · 컬러 이미지 합성곱 · 패딩 · 풀링) — 다음은 p.25 풀링 실습 · p.26 완전 연결 계층 · p.27 활성화 함수
📝 필기 → [`PIL 라이브러리 실습.ipynb`](./lecture/PIL%20라이브러리%20실습.ipynb) · [`CNN_실습1.ipynb`](./lecture/CNN_실습1.ipynb) · [`CNN_실습2.ipynb`](./lecture/CNN_실습2.ipynb) — 수업의 인물 사진(Lenna · rm · pedestrian)은 공개 저장소에 올리지 않고 `cat.jpg` · `goods.png` 로 같은 코드를 실행

⚙️ **설치 · 실행** — `pip install pillow numpy matplotlib scipy torch transformers` → 노트북과 같은 폴더에 `cat.jpg` · `goods.png` → 위에서부터 실행 (세 노트북 모두 CPU 에서 끝까지 실행 · 오류 0)

---

## 1. 컴퓨터 비전 · 이미지는 숫자 배열 (교재 p.3~5)

| 분야 | 답하는 질문 | 출력 |
|---|---|---|
| 분류 (Classification) | 이 사진은 **무엇**인가 | 클래스 + 확률 |
| 객체 탐지 (Object Detection) | **무엇이 어디에** 있나 | 클래스 + 박스 |
| 분할 (Segmentation) | **픽셀마다** 무엇인가 | 이미지 크기의 클래스 지도 (의미 / 인스턴스) |

![이미지는 숫자 애니메이션](./lecture/images/anim_01_image_as_numbers.gif)

🎬 `cat.jpg` 를 고양이 눈까지 확대하면 결국 숫자 칸이다. 컬러는 (448, 680, 3) 배열, 흑백 10×10 조각은 0(검정) ~ 255(흰색) 숫자 100개. 주황 칸 (140, 390) 의 [R, G, B] = [122, 118, 93] 은 `0.299·R + 0.587·G + 0.114·B` = 116 으로 흑백이 된다.

---

## 2. PIL 로 읽고 · 속성 보기 · 크기 바꾸기 (교재 p.6~7)

```python
img1 = Image.open('cat.jpg')                    # 📝 Colab 드라이브 경로 → 같은 폴더
img1.filename, img1.format, img1.mode, img1.size   # 'cat.jpg', 'JPEG', 'RGB', (680, 448)
np.array(img1).shape                            # (448, 680, 3)  ← (높이, 너비, 채널)
img1.resize((224, 224))                         # 비율 1.52 → 1.00 : 찌그러짐
kept = img1.copy(); kept.thumbnail((224, 224))  # kept.size = (224, 148) : 비율 유지 (제자리에서 바꿈)
```

| 도구 | 같은 사진의 '크기' |
|---|---|
| PIL `img.size` | **(너비, 높이)** = (680, 448) |
| 넘파이 · OpenCV `arr.shape` | **(높이, 너비, 채널)** = (448, 680, 3) |
| PyTorch 모델 입력 (교재 p.19) | **(채널, 높이, 너비)** = (3, 448, 680) |

---

## 3. 합성곱 — 필터를 밀며 곱해 더하기 (교재 p.9~15 · 필기 실습1)

```python
import numpy as np

def convolution_2d(input_matrix, kernel):
    '''2차원 합성곱(교차 상관) — 필터를 한 칸씩 밀며 겹친 칸끼리 곱해 모두 더한다 (stride 1 · 패딩 0)'''
    H, W = input_matrix.shape                 # 입력의 높이 · 너비          예) 5, 5
    FH, FW = kernel.shape                     # 필터의 높이 · 너비          예) 3, 3
    OH = H - FH + 1                           # 필터가 세로로 놓일 수 있는 위치 수 (교재 p.14) 예) 5 - 3 + 1 = 3
    OW = W - FW + 1                           # 필터가 가로로 놓일 수 있는 위치 수           예) 3
    output_matrix = np.zeros((OH, OW))        # 결과를 담을 (3, 3) 그릇 — 실수(float)라 결과가 -4. 처럼 나온다
    for r in range(OH):                       # 필터의 위쪽 끝 행 : 0 → 1 → 2 (아래로 한 칸씩)
        for c in range(OW):                   # 필터의 왼쪽 끝 열 : 0 → 1 → 2 (오른쪽으로 한 칸씩)
            window = input_matrix[r:r+FH, c:c+FW]           # ① 필터와 겹치는 3×3 영역 잘라내기(윈도우)
            output_matrix[r, c] = np.sum(window * kernel)   # ② 같은 자리끼리 곱하고(* : 원소별 곱) 9개를 모두 더함
    return output_matrix                      # 특징 맵(feature map) — 모양 (OH, OW)

img = np.array([[1, 2, 3, 0, 1],              # 필기의 (5, 5) 가상 입력 이미지
                [0, 1, 2, 4, 0],
                [1, 0, 1, 2, 3],
                [3, 2, 0, 1, 0],
                [0, 1, 4, 2, 1]])
kernel = np.array([[1, 0, -1],                # (3, 3) 세로 윤곽선 필터 : 왼쪽 열 − 오른쪽 열
                   [1, 0, -1],                #   → 왼쪽이 밝고 오른쪽이 어두우면 큰 값
                   [1, 0, -1]])
print(convolution_2d(img, kernel))            # [[-4. -3.  2.] [ 1. -4.  0.] [-1. -2.  1.]]

# r=0, c=0 일 때 한 번 따라가기
#   window          = img[0:3, 0:3] = [[1, 2, 3], [0, 1, 2], [1, 0, 1]]
#   window * kernel =                 [[1, 0, -3], [0, 0, -2], [1, 0, -1]]
#   np.sum(...)     = 1 - 3 - 2 + 1 - 1 = -4  → output_matrix[0, 0]
```

![합성곱 슬라이딩 애니메이션](./lecture/images/anim_02_convolution_sliding.gif)

🎬 교재 p.11 예제 : 4×4 입력 위로 3×3 필터를 한 칸씩 밀며 겹친 칸끼리 곱해 더한다 (필터 0 칸은 생략). 네 위치의 합 6 · 7 · 10 · 8 이 차례로 채워져 `[[6, 7], [10, 8]]` — 교재 손 계산 · scipy `correlate2d` · PyTorch `conv2d` 와 같다.

- 필기 예제(5×5 · 세로 윤곽선 필터)의 결과 `[[-4,-3,2],[1,-4,0],[-1,-2,1]]` 도 `correlate2d` · PyTorch 와 같고, **`convolve2d` 와는 부호가 반대**다 → 딥러닝의 '합성곱' 은 정확히는 필터를 뒤집지 않는 **교차 상관**

---

## 4. stride · 패딩 (교재 p.16~17 · p.22~23)

$$OH = \frac{H + 2P - FH}{S} + 1$$

![stride · 패딩 애니메이션](./lecture/images/anim_03_stride_padding.gif)

🎬 앞부분 : 교재 p.16 — 2×2 필터를 **2칸씩** 건너뛰어 `(4 − 2) / 2 + 1 = 2` → `[[1, 1], [1, 1]]`. 뒷부분 : 교재 p.23 — 4×4 입력에 0 을 한 겹(회색) 둘러 6×6 으로 만들고 3×3 필터를 16번 밀면 출력이 입력과 같은 4×4 `[[7,12,10,2],[4,15,16,10],[10,6,15,6],[8,10,4,3]]`. 패딩이 없으면 2×2 `[[15,16],[6,15]]` 로 줄어든다.

- `(H − FH) / S` 가 나누어떨어지지 않으면 **내림** (6×6 · 3×3 · stride 2 → 2.5 → 2)
- 컬러(3차원) : 입력 (C, H, W) 와 필터 (C, FH, FW) 의 **채널 수가 같아야** 하고, 채널별 결과를 더해 1장 → 필터 FN 개면 (FN, OH, OW). 직접 구현이 PyTorch 와 같았다 (교재 p.18~20)

---

## 5. 풀링 — 특징 맵 줄이기 (교재 p.24)

![풀링 애니메이션](./lecture/images/anim_04_pooling.gif)

🎬 2×2 창을 stride 2 로 옮기며 창마다 하나만 남긴다 — Max `[[2, 3], [4, 2]]`(교재와 같음) · Average `[[1.00, 1.50], [2.25, 1.00]]` · Min 은 모두 0. 학습할 가중치가 없고 데이터는 1/4 이 된다. 마지막 장면 : (0, 0) 에 튀는 값 20 을 넣으면 Max 는 **20 을 그대로** 남기고 Average 도 5.75 로 줄일 뿐 — 교재의 '노이즈 제거' 는 정확하지 않다.

- 대신 **2×2 창 안에서** 큰 값의 위치가 바뀌어도 결과가 같다(창 경계를 넘으면 달라짐) → 작은 위치 변화에 덜 민감해진다

---

## 6. 필터를 진짜 사진에 — 사람이 정한 필터 (교재 p.10 · p.13 · p.21)

![필터 적용 애니메이션](./lecture/images/anim_05_filters_on_image.gif)

🎬 같은 합성곱 함수로 흑백 고양이 사진(224×340)을 한 줄씩 훑으면 Sobel 세로 필터(교재 p.10 왼쪽)가 세로 윤곽선을 밝게 표시한다. 이어서 필터 숫자만 바꾸면 Sobel 가로 · 흐리게(평균) · 선명하게가 된다.

- 결과 값은 −949 ~ 972 처럼 0~255 를 벗어난다 — 합성곱 결과는 '이미지' 가 아니라 **특징의 세기**
- 📝 0 패딩의 부작용 : 밝은 사진 둘레에 0 을 두르면 테두리에 **가짜 윤곽선** — Sobel 세로 결과의 절댓값 평균이 맨 왼쪽 열 797 vs 안쪽 30. 가장자리를 거울처럼 비추는 `reflect` 패딩이면 0

---

## 7. 사전 학습 모델로 분류 — ResNet-50(CNN) vs ViT (필기 실습2)

```python
resnet_classifier = pipeline(task="image-classification", model="microsoft/resnet-50")
vit_classifier = pipeline(task="image-classification", model="google/vit-base-patch16-224")
resnet_classifier(cat_image)    # [{'label': 'tabby, tabby cat', 'score': 0.905}, ...] 상위 5개
```

| | ResNet-50 | ViT-B/16 |
|---|---|---|
| 구조 | CNN — Conv2d 53개 + 지름길(skip connection) | **트랜스포머** — Conv2d 는 16×16 조각 자르기 1개뿐 → 토큰 (197, 768) |
| 파라미터 · CPU 1장 | 25.6M · 83 ms | 86.6M · 224 ms |
| 전처리 | 짧은 변 256 → **가운데 224 자르기** · ImageNet 평균/표준편차 | 비율 무시 **224×224 로 누름** · 0.5/0.5 |
| 고양이 1위 (수업 / 정리) | tabby 0.9053 / 0.9050 | tabby 0.6953 / 0.6952 |
| 옷 1위 (수업 / 정리) | sweatshirt 0.9536 / 0.9532 | sweatshirt 0.5330 / 0.5329 |

![ResNet-50 특징 맵 애니메이션](./lecture/images/anim_06_resnet_feature_maps.gif)

🎬 고양이 사진이 ResNet-50 을 지나는 과정. 전처리 (3, 224, 224) → conv1 7×7 필터 64개 (64, 112, 112) → max pooling (64, 56, 56) → 단계 1~4 에서 **가로 · 세로는 줄고 채널은 늘어** (2048, 7, 7) → 평균 풀링 2048 개 숫자 → 1000 개 클래스 확률 tabby 0.905. 앞쪽 특징 맵은 털 무늬 · 경계처럼 작은 특징에, 뒤쪽 맵은 칸이 굵어지는 대신 귀 · 몸처럼 큰 부분이 있는 자리에 반응한다.

- ResNet-50 첫 층의 **학습한 필터 64개**를 그려 보면 사람이 정하지 않았는데 Sobel 같은 윤곽선 · 색 대비 · 줄무늬 필터가 생겼다 (교재 p.21 '필터를 학습')
- 두 모델 모두 ImageNet 1000 개 클래스 안에서만 고른다 — '긴팔 줄무늬 티셔츠' 클래스가 없어 sweatshirt(841) · jersey(610) 중 가까운 것을 고른 것

**변형 사진 비교 실험** (1위 · 확신도)

| 변형 | 고양이 | 옷 |
|---|---|---|
| 좌우 반전 | 둘 다 tabby 유지 | 둘 다 sweatshirt 유지 |
| 흑백 | 유지 · ResNet 확신도 0.90 → 0.51 | 유지 |
| 90도 회전 | 유지 | **둘 다 틀림** (grille · pencil box) |
| 저해상도 32×32 | **둘 다 Egyptian cat** | ResNet 유지 · ViT cloak |
| 가운데 1/2 확대 | 유지 | ResNet radio · ViT 유지 |

---

## 정리

| 개념 | 핵심 | 확인한 숫자 |
|---|---|---|
| 이미지 | (높이, 너비, 채널) uint8 배열 — PIL `size` 는 (너비, 높이) | (448, 680, 3) · 픽셀 [122, 118, 93] → 116 |
| 합성곱 | 필터를 밀며 곱해 더함 = 교차 상관 | p.11 `[[6,7],[10,8]]` |
| 출력 크기 | (H + 2P − FH) / S + 1 (내림) | p.16 stride 2 → 2×2 · p.23 패딩 1 → 4×4 |
| 3차원 | 입력 · 필터 채널 수 같게 · 채널별 결과를 더함 | (3,4,4) * (4,3,3,3) → (4,2,2) |
| 풀링 | 창마다 하나 · 가중치 없음 · 데이터 1/4 | max `[[2,3],[4,2]]` · 튀는 값 20 은 남음 |
| 필터 | 사람이 정함(Sobel) vs CNN 이 학습함 | ResNet-50 conv1 (64, 3, 7, 7) |
| 사전 학습 모델 | processor(전처리) → 모델 → softmax | ResNet tabby 0.905 · ViT 0.695 |

---

## 🔁 복습

**필기 · 교재에서 고친 부분**
- [x] 필기 경로 Colab 드라이브 · `C:\Users\...\cat.jpg` → 노트와 같은 폴더의 상대 경로
- [x] 필기 PIL 실습이 이미지를 열기만 하고 끝 → 교재 p.6 의 속성 · 출력 · 크기 조절까지 이어서 실행
- [x] 필기 '합성곱 연산' → 딥러닝 '합성곱' 은 교차 상관 (scipy `convolve2d` 는 필터를 뒤집어 결과가 다름)
- [x] 필기 `CNN_실습2` 의 ViT → CNN 이 아니라 트랜스포머 (합성곱은 조각 자르기 1개)
- [x] 필기 결과 ResNet 0.95 · ViT 0.53 의 비교 → 점수(확신도) ≠ 정확도 (1위는 같음) · pipeline 기본 상위 5개(`top_k=5`)
- [x] 교재 p.4 'Segmentation = pixel 단위로 Object Detection' → 픽셀마다 클래스를 붙이는 일 (의미 / 인스턴스 분할)
- [x] 교재 p.5 '픽셀은 0~255' → 채널당 8비트 이미지 기준 (16비트 PNG 0~65535 · 모델 입력은 정규화한 실수)
- [x] 교재 p.6 `img.size` · `resize((w, h))` → (너비, 높이) 순서 · resize 는 비율을 지키지 않음 (`thumbnail`)
- [x] 교재 p.8 CNN 종류에 YOLO → CNN 기반 **객체 탐지** 모델 계열
- [x] 교재 p.16 `OH = (H − FH)/S + 1` → 나누어떨어지지 않으면 내림 · 패딩 포함 `(H + 2P − FH)/S + 1`
- [x] 교재 p.19 '(Channel, Height, Width) 순' → PyTorch 약속 · 사진을 넘파이로 읽으면 (H, W, C)
- [x] 교재 p.22 '패딩 목적 = 특징 맵 크기를 입력과 동일하게' → 출력 크기 조절 + 가장자리 정보 보존 (패딩 2 면 더 커짐) · 0 패딩은 가짜 윤곽선을 만들 수 있음
- [x] 교재 p.24 '풀링 효과 : 노이즈 제거' → 압축 · 창 안의 작은 위치 변화에 덜 민감 — max 풀링은 튀는 값을 그대로 남김

**직접 해본 것**
- 사진을 넘파이 배열로 바꿔 픽셀 값 · 흑백 공식 · 채널 확인 · `resize` vs `thumbnail`
- 필기 합성곱 함수를 scipy `correlate2d` / `convolve2d` · PyTorch `conv2d` 와 대조
- stride · 패딩 · 3차원 합성곱 · max/avg/min 풀링을 직접 구현해 교재 예제 p.11 · 16 · 23 · 24 와 PyTorch 로 확인
- Sobel · 흐림 · 선명 필터를 고양이 사진에 적용 · 0 패딩 vs reflect 패딩 테두리 비교
- ResNet-50 · ViT 를 CPU 에서 다시 실행해 수업 결과와 비교 · 두 모델이 보는 224×224 를 되돌려 그림
- ResNet-50 첫 층 필터 64개 · 특징 맵 · 단계별 모양 · 변형 사진 6종 비교 실험
- `FuncAnimation` 으로 이미지 = 숫자 · 합성곱 · stride/패딩 · 풀링 · 필터 · ResNet 특징 맵 애니메이션

**막혔던 부분 / 질문**
- [ ] 풀링 실습 (교재 p.25) — PyTorch `nn.MaxPool2d` 로 특징 맵 줄이기
- [ ] 완전 연결 계층 · 활성화 함수 (교재 p.26~27) — 특징 맵 2048 개 숫자가 1000 개 점수가 되는 마지막 층
- [ ] 우리 상품 사진(긴팔 / 반팔 / 니트)으로 ResNet-50 의 마지막 층만 바꿔 파인튜닝하면 몇 장이 필요할까
- [ ] ViT 가 CNN 보다 데이터가 많아야 잘 된다는 말 — ImageNet-21k 사전 학습의 역할 확인

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

---

## 🔗 참고 링크

- [Pillow — Image 모듈](https://pillow.readthedocs.io/en/stable/reference/Image.html) · [Image.convert (흑백 공식)](https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.Image.convert)
- [PyTorch `nn.Conv2d`](https://pytorch.org/docs/stable/generated/torch.nn.Conv2d.html) · [`nn.MaxPool2d`](https://pytorch.org/docs/stable/generated/torch.nn.MaxPool2d.html) · [scipy `correlate2d`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.correlate2d.html)
- [Image Kernels 시뮬레이터 (Setosa, 교재 p.13)](https://setosa.io/ev/image-kernels/) · [CS231n — Convolutional Networks](https://cs231n.github.io/convolutional-networks/)
- [microsoft/resnet-50](https://huggingface.co/microsoft/resnet-50) · [Deep Residual Learning (He et al., 2015)](https://arxiv.org/abs/1512.03385)
- [google/vit-base-patch16-224](https://huggingface.co/google/vit-base-patch16-224) · [An Image is Worth 16x16 Words (Dosovitskiy et al., 2020)](https://arxiv.org/abs/2010.11929)
- [Transformers — Image classification pipeline](https://huggingface.co/docs/transformers/main_classes/pipelines#transformers.ImageClassificationPipeline)
- 이전 : [Day 061 — sLLM · QLoRA](../2026-12-03/README.md)
