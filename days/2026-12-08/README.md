---
day: 064
date: 2026-12-08
weekday: 화
week: 15
phase: LLM (초거대언어모델)
title: 멀티모달 2일차 — 풀링 실습 · 완전 연결 계층 · 활성화 함수(sigmoid · softmax) · 대표 이미지 분류 모델(VGG16 · ResNet · MobileNet · EfficientNet · ViT) · YOLO26 객체 탐지 · BLIP 이미지 캡셔닝 · ViT 임베딩 · CLIP 제로샷
tags: python, multimodal, 멀티모달, cnn, pooling, maxpool2d, fully-connected, flatten, activation-function, relu, sigmoid, softmax, vgg16, resnet, shortcut, residual, mobilenet, efficientnet, vit, vision-transformer, patch-embedding, cls-token, position-embedding, self-attention, attention-rollout, object-detection, yolo, yolo26, yolo11, ultralytics, nms, bgr, coco, image-captioning, blip, encoder-decoder, beam-search, image-embedding, cosine-similarity, clip, zero-shot, contrastive-learning, hypothesis-template, transformers, pipeline, pytorch
---

# Day 064 · 2026-12-08 (화)

`LLM (초거대언어모델)` · 15주차

> **한 줄 요약** — CNN 의 끝부분(**풀링 → fc 층 → sigmoid / softmax**)을 PyTorch 로 계산해 교재 p.29 softmax 예제(`0.90`)를 확인하고, 대표 모델 6개를 비교해 VGG16 파라미터의 **89% 가 fc 층**임을 봤다. 50층을 쌓은 실험에서 일반 신경망은 기울기가 10⁻²¹ 로 사라져 반반 찍기(50%)에 머물렀고 **지름길(ResNet)** 을 넣으니 99.8% 까지 학습됐다. 이어서 사전 학습 모델 4가지 — **YOLO26** 객체 탐지 · **BLIP** 캡셔닝 · **ViT** 임베딩 · **CLIP** 제로샷 — 를 CPU 에서 다시 돌렸다. 수업 사진 결과는 YOLO · BLIP 모두 수업과 같았고, 필기의 ViT `pool=True` 임베딩은 **불러올 때마다 무작위로 만든 층**을 거친다는 것, YOLO `plot()` 은 BGR · CLIP 점수는 후보끼리의 softmax 라는 것을 직접 확인했다.

📂 실습 노트북
- [`lecture/cnn_fc_activation_models.ipynb`](./lecture/cnn_fc_activation_models.ipynb) — 풀링 · fc · 활성화 함수 · sigmoid / softmax · CNN 조립 · 대표 모델 비교 · 지름길 실험 (교재 p.25~34)
- [`lecture/yolo26_object_detection.ipynb`](./lecture/yolo26_object_detection.ipynb) — YOLO26 탐지 · BGR · 신뢰도 임계값 · NMS 모드 · YOLO11 비교 (교재 p.35~37, 필기 `CNN_실습3`)
- [`lecture/image_captioning_blip.ipynb`](./lecture/image_captioning_blip.ipynb) — BLIP 캡셔닝 · 단어를 하나씩 고르는 과정 · greedy vs beam (교재 p.38~41, 필기 `CNN_실습4`)
- [`lecture/vit_embedding_similarity.ipynb`](./lecture/vit_embedding_similarity.ipynb) — ViT 토큰 · 어텐션 지도 · 임베딩 · 코사인 유사도 (교재 p.42~46, 필기 `CNN_실습5` · `5_1`)
- [`lecture/clip_zero_shot.ipynb`](./lecture/clip_zero_shot.ipynb) — CLIP 제로샷 · 템플릿 · 유사도 표 (교재 p.47~51, 필기 `CNN_실습6`)
- 필기 `CNN_실습1` · `CNN_실습2` 는 Day 063 과 같은 실습 → [Day 063 정리](../2026-12-07/README.md)

📊 실습 이미지 → [`cat.jpg`](./lecture/cat.jpg) · [`goods.png`](./lecture/goods.png) · [`dog1.png`](./lecture/dog1.png) · [`dog2.png`](./lecture/dog2.png) (강아지 2장은 수업 노트북 출력에서 꺼낸 그림)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 6개** (교재 예제 숫자 · 실제 실행 결과로 그림)
📖 교재 → `27. 자연어-이미지 멀티모달` **p.25~50** (풀링 실습 · 완전 연결 계층 · 활성화 함수 · 대표 이미지 분류 모델 · pipeline · Object Detection · YOLO · 이미지 캡셔닝 · ViT · CLIP) + p.51 CLIP 실습 — 다음은 p.52 Salesforce BLIP
📝 필기 → [`CNN_실습1`](./lecture/CNN_실습1.ipynb) ~ [`CNN_실습6`](./lecture/CNN_실습6.ipynb) · [`CNN_실습5_1`](./lecture/CNN_실습5_1.ipynb) — 수업의 사람 사진(`pedestrian.jpg` · `drinkers.jpg` 등)은 올리지 않고, `CNN_실습3` 원본의 사진 출력 2개는 지워서 올림

⚙️ **설치 · 실행** — `pip install torch torchvision transformers ultralytics huggingface_hub pillow matplotlib` → 노트북과 같은 폴더에 이미지 4장 → 위에서부터 실행 (다섯 노트북 모두 CPU 에서 끝까지 실행 · 오류 0)

> **출력 표시** — 표시 없음 = 실제 실행 · `📼` 수업 필기 출력을 옮김(비교용) · `📝` 고친 부분 · 보충

---

## 1. CNN 의 끝부분 — 풀링 · fc 층 · 출력층 활성화 함수 (교재 p.25~29)

```python
nn.MaxPool2d(2)(x)                     # p.24 예제 → [[2, 3], [4, 2]] · 파라미터 0개
fc = nn.Linear(8, 3)                   # 특징 맵 (2, 2, 2) 을 Flatten → 8 → y = Wx + b · 파라미터 8×3+3 = 27
torch.sigmoid(z)                       # 이진 : 확률 0~1 → 임계값 0.5 로 True / False
torch.softmax(torch.tensor([1.3, 5.1, 2.2, 0.7, 1.1]), 0)   # 다중 : [0.0202, 0.9025, 0.0497, 0.0111, 0.0165]
```

![softmax · sigmoid 애니메이션](./lecture/images/anim_01_softmax_sigmoid.gif)

🎬 왼쪽 : 교재 p.29 의 출력층 값 z 를 e^z 로 바꾸면(합 181.7) 큰 값이 훨씬 커지고, 합으로 나누면 클래스 1 이 0.90 인 확률(합 1)이 된다. 오른쪽 : sigmoid 는 z 를 0~1 확률로 바꾸고, **임계값 0.5** 와 비교해서야 True / False 가 정해진다.

| 활성화 함수 | 기울기 | 쓰는 곳 |
|---|---|---|
| 계단 (교재 p.27) | 어디서나 0 → 학습 불가 | 퍼셉트론 (딥러닝에서 안 씀) |
| ReLU | 1 또는 0 | CNN 은닉층 (VGG · ResNet) |
| sigmoid | 최대 0.25 | 이진 분류 출력층 |
| softmax | — | 다중 분류 출력층 |

---

## 2. 대표적인 이미지 분류 모델 (교재 p.30~32)

| 모델 | 발표 | 파라미터 | 계산량 | ImageNet top-1 |
|---|---|---|---|---|
| VGG16 | 2014 | 138.4M | 15.47 G | 71.6% |
| ResNet-50 | 2015 | 25.6M | 4.09 G | 76.1% |
| MobileNetV2 / V3-L | 2018 / 2019 | 3.5M / 5.5M | 0.30 / 0.22 G | 71.9% / 74.0% |
| EfficientNet-B0 | 2019 | 5.3M | 0.39 G | 77.7% |
| ViT-B/16 | 2020 | 86.6M | 17.56 G | 81.1% |

(구조는 직접 만들어 파라미터를 세고, 계산량 · 정확도는 torchvision 공개 기록)

- VGG16 은 Conv 13 · MaxPool 5 · Dense 3 으로 교재와 같고, **파라미터의 89% 가 fc 3층**(7×7×512 = 25,088 을 그대로 펴서 4,096 과 연결)이다

![지름길 실험 애니메이션](./lecture/images/anim_02_resnet_shortcut.gif)

🎬 나선형 데이터 1,000개를 같은 조건으로 1,500번 학습했다. 점선(일반 신경망) 20층은 69.1%, 50층은 손실 0.693 = 반반 찍기(50.0%)에 머문다 — 맨 앞 층까지 오는 기울기가 10⁻⁹ · 10⁻²¹ 로 사라졌다. 실선(층마다 `F(x) + x`)은 20층이 200단계 안에 100%, 50층은 처음에 손실이 크게 튀었다가 99.8% 에 닿는다.

---

## 3. YOLO26 객체 탐지 — 무엇이 · 어디에 (교재 p.35~37 · 필기 실습3)

```python
model = YOLO(hf_hub_download(repo_id="ultralytics/YOLO26", filename="yolo26n.pt"))
result = model.predict(source=img, conf=0.25)      # 추론만 (학습은 model.train)
for cls, conf, xyxy in zip(result[0].boxes.cls, result[0].boxes.conf, result[0].boxes.xyxy): ...
rgb = result[0].plot()[..., ::-1]                  # 📝 plot() 은 BGR → 뒤집어서 출력
```

![YOLO 신뢰도 임계값 애니메이션](./lecture/images/anim_03_yolo_confidence.gif)

🎬 실습 사진 4장을 이어 붙인 장면에서 신뢰도 임계값 `conf` 를 바꾸면 남는 상자가 달라진다. 0.02 에서는 6개(티셔츠를 `person` 0.23 으로 잘못 잡는 등), 기본값 0.25 에서는 cat 0.92 · dog 0.85 · **teddy bear 0.79**(두 번째 강아지를 곰 인형으로) 3개, 0.9 에서는 고양이 하나만 남는다. 셔츠는 COCO 80 클래스에 없어 끝까지 못 잡는다.

- 수업 사진(사람 · 자동차 거리 사진)은 이 노트에서 **사진 없이 글자 · 상자 위치로만** 확인했다 — 사람 1 · 자동차 6 · 트럭 2 · 핸드백 1 로 수업과 같다
- 📝 필기 셀 8 의 `plt.imshow(result[0].plot())` 은 **파랑 ↔ 빨강이 뒤바뀐다** (픽셀 [178 159 142] → [142 159 178]). 셀 9 의 오류 `cv2.cvColor` 는 `cv2.cvtColor` 의 오타
- 📝 `ultralytics 8.4` 의 `predict()` 기본값(`nms=None`)에서는 YOLO26 도 **NMS 를 쓰는 머리**로 동작한다 — NMS 없는 머리는 `nms=False` 로 켜야 하고, 그러면 수업 사진 결과가 자동차 7 · 트럭 1 로 바뀐다. CPU 추론 시간은 YOLO26n 20.7 ms · `nms=False` 16.6 ms · YOLO11n 16.9 ms 로 차이가 작았다

---

## 4. BLIP 이미지 캡셔닝 — 이미지 → 문장 (교재 p.38~41 · 필기 실습4)

```python
captioner = pipeline(task="image-text-to-text", model="Salesforce/blip-image-captioning-base")
captioner(images=img, text="", max_new_tokens=30)            # 'a cat laying on the floor looking up'
captioner(images=img, text="a photo of", max_new_tokens=30)  # 'a photo of a cat' — 시작 문구에 이어 쓰기
```

![캡션 생성 애니메이션](./lecture/images/anim_04_caption_generation.gif)

🎬 디코더가 `[DEC]` 에서 시작해, 매 단계 **지금까지 만든 단어 + 이미지 벡터 577개**를 보고 다음 단어 확률을 계산한다. 가장 높은 단어를 고르며 'a(0.50) cat(0.55) laying(0.41) on(0.77) the floor looking up' 을 만들고, 끝 토큰 `[SEP]`(0.72)에서 멈춘다.

| | 교재 (고전 · Show and Tell 2015) | 수업 모델 BLIP (2022) |
|---|---|---|
| 인코더 | CNN → 특징 벡터 1개 | ViT (384×384 → 조각 576개) · 86.1M |
| 디코더 | LSTM | 트랜스포머 · 교차 어텐션 · 137.9M |
| 시작 · 끝 | `<start>` · `<end>` | `[DEC]`(30522) · `[SEP]`(102) |

- 수업 사진 캡션 2개('a woman walking across a crosswalk in a city' · 'a photo of a woman crossing the street')는 **글자까지 같았다**
- 정해진 라벨 중에서 고르는 분류 · 탐지와 달리, 셔츠를 'a black and white striped shirt with a pocket' 이라고 말할 수 있다. 단어 조각 단위로 만들어서 'golden retrieve(r)' 처럼 마지막 조각을 빠뜨리기도 한다

---

## 5. ViT — 조각 토큰 · 셀프 어텐션 · 이미지 임베딩 (교재 p.42~46 · 필기 실습5)

```python
grid = vit.vit.embeddings.patch_embeddings.projection(x)   # Conv2d 16×16 stride 16 → (1, 768, 14, 14)
tokens = vit.vit.embeddings(x)                              # [CLS] + 196 조각 + 위치 → (1, 197, 768)
```

![ViT 조각 · 어텐션 애니메이션](./lecture/images/anim_05_vit_patches_attention.gif)

🎬 강아지 사진을 16×16 조각 196개로 잘라 한 줄로 세우고 [CLS] 를 붙이면 197 토큰 × 768. 4번째 층과 rollout(12층 누적) 어텐션은 **눈 · 코 · 얼굴**에 모이지만, 마지막 층의 [CLS] 어텐션은 **배경 몇 조각**에 몰린다(5조각에 19~38%) — 어텐션 지도 한 장으로 '모델이 본 곳' 을 단정하면 안 된다.

- 📝 필기의 `pipeline("image-feature-extraction", pool=True)` 는 [CLS] 를 **pooler 층**에 한 번 더 통과시키는데, 이 모델에는 pooler 가중치가 없어(필기 출력 `MISSING`) **불러올 때마다 무작위로 만든다.** 두 번 실행하니 cat-dog1 유사도가 0.14 · 0.22 로 달랐다 — 수업 값(0.2187 · 0.1969 · 0.8013)도 재현되지 않는다
- 고친 방법(`pool=False` 의 `[0][0]` = [CLS] 벡터) : cat-dog1 0.224 · cat-dog2 0.160 · **dog1-dog2 0.795** — 강아지끼리 가장 비슷하다
- 📝 필기 출력의 이름도 고쳤다 : `[cat] vs [dog1]` 두 번 → 두 번째는 `[cat] vs [dog2]`, `[dog2] vs [dog2]` → `[dog1] vs [dog2]`

---

## 6. CLIP 제로샷 — 이미지와 문장을 같은 공간에 (교재 p.47~51 · 필기 실습6)

```python
classifier = pipeline(task='zero-shot-image-classification', model='openai/clip-vit-large-patch14')
classifier(image=img, candidate_labels=['cat', 'dog', 'shirt', 'car'])          # cat 0.996 · dog 0.998 · shirt 1.000
classifier(image=img, candidate_labels=sentences, hypothesis_template="{}")    # 📝 완성 문장이면 템플릿 끄기
```

![CLIP 유사도 표 애니메이션](./lecture/images/anim_06_clip_similarity.gif)

🎬 사진 4장 × 설명 4개의 코사인 유사도 표(교재 p.49)를 채우면 **행마다 대각선(맞는 짝)이 가장 높다** (대각선 평균 0.254 vs 나머지 0.124). 이어서 라벨만 바꿔 'This is a photo of {라벨}.' 중 가장 가까운 것을 고르는 제로샷 분류(교재 p.50) 결과가 나온다.

- 📝 pipeline 은 후보를 `"This is a photo of {}."` 에 끼워 넣는다. 필기처럼 'A photo of people …' 완성 문장을 주면 'This is a photo of A photo of …' 가 된다 → `hypothesis_template="{}"`
- 📝 점수는 `softmax(100 × 코사인 유사도)` — 후보끼리 나눈 상대 확률이다. 고양이 사진에 '자동차 · 비행기 · 피자' 만 주면 코사인 유사도는 0.12~0.14 로 모두 낮은데도 'a car' 가 0.855 를 받는다
- 필기의 연예인 이름 후보로 인물 사진을 맞히는 실습(`text1`)은 실행하지 않았다 — 실존 인물 식별은 초상권 · 개인정보 문제가 있다

---

## 정리

| 과제 | 모델 | 입력 → 출력 | 라벨 | 오늘 확인한 것 |
|---|---|---|---|---|
| 분류 | ResNet · ViT | 사진 → 1000개 중 확률 | 고정 (ImageNet) | softmax · fc · 지름길 |
| 탐지 | YOLO26 | 사진 → 상자 + 클래스 + 신뢰도 | 고정 (COCO 80) | BGR · 임계값 · NMS 기본값 |
| 캡셔닝 | BLIP | 사진 → 문장 | 없음 (단어 조합) | 단어별 확률 · beam |
| 임베딩 | ViT | 사진 → 768 벡터 | 없음 | `pool=True` 무작위 · [CLS] 로 해결 |
| 제로샷 | CLIP | 사진 + 문장들 → 가장 가까운 문장 | 마음대로 | 템플릿 · 상대 확률 |

---

## 🔁 복습

**필기 · 교재에서 고친 부분**
- [x] 필기 `CNN_실습1` '중첨' · `(3.4)` · 'maske' · `np.zers()` → 중첩 · (3, 4) · mask · `np.zeros()`
- [x] 필기 `CNN_실습3` `#학습&추론` → `predict()` 는 추론만 · 'conf 25% 이하' → 0.25 **미만**을 버림
- [x] 필기 `CNN_실습3` `plt.imshow(result[0].plot())` → BGR 이라 색이 뒤바뀜 · 오류 `cv2.cvColor` → `cv2.cvtColor`
- [x] 필기 `CNN_실습4` `intial_text` · `max_length (=21)` 경고 → `initial_text` · `max_new_tokens`
- [x] 필기 `CNN_실습5_1` 출력 이름 `[cat] vs [dog1]` 중복 · `[dog2] vs [dog2]` → `[cat] vs [dog2]` · `[dog1] vs [dog2]` · 주석 '첫 번째 강아지' → 두 번째
- [x] 필기 `pool=True` = 'CLS 토큰 임베딩' → 무작위 pooler 를 거친 값 (재현 불가) → `pool=False` 의 `[0][0]`
- [x] 내 필기 `CNN_실습5` `print("=",50)` · '백터' → `print("="*50)` · 벡터
- [x] 필기 `CNN_실습6` `classiflier` · 완성 문장 후보 → `classifier` · `hypothesis_template="{}"`
- [x] 교재 p.26 fc 입력 = 특성 맵 → **1차원으로 편 벡터**(Flatten 또는 평균 풀링) · 회귀도 가능
- [x] 교재 p.27 활성화 함수 예 = 계단 함수 → 기울기 0 이라 학습 불가 · 은닉층은 ReLU
- [x] 교재 p.28 sigmoid → True / False → sigmoid 는 확률, 임계값으로 True / False
- [x] 교재 p.31 shortcut = '정보 소실 문제 해결' → 깊을수록 학습 오차가 커지는 성능 저하(degradation) · 기울기 전달
- [x] 교재 p.32 MobileNet (2017) · EfficientNet '최고 수준' → V1 이 2017 · 2019년 발표 당시 기준
- [x] 교재 p.36 YOLO '2016년 출시' → 논문 2015년 6월 공개 · CVPR 2016 · 버전마다 만든 곳이 다름
- [x] 교재 p.36 YOLO26 'NMS 제거로 압도적인 추론 속도' → NMS 없는 머리는 있지만 기본값은 NMS 사용 · 'CPU 최대 43%' 는 Ultralytics 발표 수치 · 직접 재 보니 차이 작음 · AGPL-3.0
- [x] 교재 p.39~40 인코더 CNN · 디코더 LSTM · '첫 Hidden State' → 고전 구조 · BLIP 은 ViT + 트랜스포머 교차 어텐션 · Show and Tell 은 첫 **입력**으로
- [x] 교재 p.42 ViT 핵심 = 'CNN 모델 대체' → 대규모 사전 학습(JFT-300M 등)이 있어야 CNN 을 앞섬
- [x] 교재 p.48 이미지 인코더 = ViT → 논문은 ResNet 버전도 공개 (수업 모델은 ViT-L/14)
- [x] 교재 p.49 다른 쌍은 '코사인 유사도 최소' → 행 · 열 softmax 교차 엔트로피로 짝보다 낮게 밀 뿐 (실제 0.08~0.21)

**직접 해본 것**
- PyTorch 로 풀링 · fc · 활성화 함수 기울기 · sigmoid 임계값 · softmax(넘침 방지) 계산
- torchvision 으로 대표 모델 6개 구조를 만들어 파라미터를 세고, VGG16 의 층 수 · fc 비중 확인
- 20 · 50층 일반 vs 잔차 신경망 학습 실험 (기울기 크기 · 손실 · 정확도)
- YOLO26n 으로 탐지 · 상자 꺼내기 · BGR 픽셀 확인 · 임계값 4단계 · `nms` 모드 · YOLO11n 비교
- BLIP 의 단계별 단어 확률 · greedy vs beam · WordPiece 조각 확인
- ViT 의 조각 · [CLS] · 위치 임베딩 · 헤드를 텐서로 확인 · 층별 어텐션 지도 · rollout · `pool=True` 두 번 실행
- CLIP 구조 · 템플릿 비교 · 코사인 유사도 vs pipeline 점수 · 4×4 유사도 표 · 한국어 라벨
- `FuncAnimation` 으로 softmax · 지름길 학습 · YOLO 임계값 · 캡션 생성 · ViT 조각 / 어텐션 · CLIP 유사도 표 애니메이션

**막혔던 부분 / 질문**
- [ ] BLIP — 이미지-텍스트 검색 · 캡셔닝 · VQA 를 한 모델로 (교재 p.52~)
- [ ] YOLO26 을 ONNX 로 내보내 CPU 속도를 다시 재면 'NMS 없음' 의 차이가 커질까
- [ ] 우리 상품 사진으로 YOLO 를 추가 학습하려면 상자를 몇 장이나 그려야 할까
- [ ] 이미지 임베딩 비교에는 분류용 ViT 와 CLIP 이미지 인코더 중 무엇이 나을까 (같은 사진으로 비교)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

---

## 🔗 참고 링크

- [PyTorch `nn.MaxPool2d`](https://pytorch.org/docs/stable/generated/torch.nn.MaxPool2d.html) · [`nn.Linear`](https://pytorch.org/docs/stable/generated/torch.nn.Linear.html) · [torchvision 모델 목록](https://pytorch.org/vision/stable/models.html)
- [VGG (Simonyan & Zisserman, 2014)](https://arxiv.org/abs/1409.1556) · [ResNet (He et al., 2015)](https://arxiv.org/abs/1512.03385) · [MobileNets (2017)](https://arxiv.org/abs/1704.04861) · [EfficientNet (2019)](https://arxiv.org/abs/1905.11946)
- [YOLO v1 (Redmon et al., 2015)](https://arxiv.org/abs/1506.02640) · [Ultralytics YOLO26 발표](https://www.ultralytics.com/blog/ultralytics-yolo26-the-new-standard-for-edge-first-vision-ai) · [ultralytics/YOLO26 (Hugging Face)](https://huggingface.co/ultralytics/YOLO26)
- [Show and Tell (Vinyals et al., 2015)](https://arxiv.org/abs/1411.4555) · [BLIP (Li et al., 2022)](https://arxiv.org/abs/2201.12086) · [Salesforce/blip-image-captioning-base](https://huggingface.co/Salesforce/blip-image-captioning-base)
- [ViT (Dosovitskiy et al., 2020)](https://arxiv.org/abs/2010.11929) · [google/vit-base-patch16-224](https://huggingface.co/google/vit-base-patch16-224) · [Vision Transformers Need Registers (Darcet et al., 2023)](https://arxiv.org/abs/2309.16588)
- [CLIP (Radford et al., 2021)](https://arxiv.org/abs/2103.00020) · [openai/clip-vit-large-patch14](https://huggingface.co/openai/clip-vit-large-patch14) · [Zero-shot image classification pipeline](https://huggingface.co/docs/transformers/main_classes/pipelines#transformers.ZeroShotImageClassificationPipeline)
- 이전 : [Day 063 — 컴퓨터 비전 · PIL · CNN 합성곱 · ResNet vs ViT](../2026-12-07/README.md)
