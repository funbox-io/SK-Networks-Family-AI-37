---
day: 065
date: 2026-12-09
weekday: 수
week: 15
phase: LLM (초거대언어모델)
title: 생성 모델 — 분별 모델 vs 생성 모델 · GAN(DCGAN)으로 MNIST 숫자 만들기 · GAN 의 문제점(기울기 소실 · 모드 붕괴 · 진동)과 개선 모델 · Stable Diffusion text-to-image · image-to-image (SDXL-Turbo 필기 → sd-turbo CPU 재현) · BLIP 캡셔닝 · ITM / ITC 검색 · VQA
tags: python, generative-model, 생성모델, discriminative-model, 분별모델, pca, mnist, gan, dcgan, generator, discriminator, convtranspose2d, batchnorm, bce-loss, label-smoothing, non-saturating-loss, mode-collapse, latent-space, interpolation, wgan-gp, lsgan, cgan, acgan, cyclegan, stylegan, diffusion-model, 확산모델, stable-diffusion, sdxl-turbo, sd-turbo, adversarial-diffusion-distillation, latent-diffusion, vae, unet, clip, tokenizer, classifier-free-guidance, guidance-scale, negative-prompt, euler-scheduler, image-to-image, strength, diffusers, bfloat16, blip, image-captioning, wordpiece, image-text-matching, itm, itc, image-text-retrieval, vqa, transformers, pytorch
---

# Day 065 · 2026-12-09 (수)

`LLM (초거대언어모델)` · 15주차

> **한 줄 요약** — **분별 모델**은 경계를, **생성 모델**은 분포를 배운다는 것을 MNIST 2 / 6 으로 확인하고(경계만으로 정확도 0.923 · 분포에서 뽑아 새 숫자 생성), 필기의 **DCGAN** 을 CPU 로 30에포크 학습했다 — 판별자 손실이 0.86 → 1.05 로 기준값 1.386 쪽으로 오르며 생성자가 따라잡았고, 숫자 분류기로 세어 보니 10개 숫자를 모두 만들지만 **9 는 많고 1 은 적었다**. 필기의 **SDXL-Turbo** 는 같은 방법으로 증류된 **sd-turbo** 로 재현해, 필기 설정(20단계 · guidance 7.5)이 권장 설정(1단계 · 0.0)보다 6배 느리고 색이 타 버린다는 것, 파이프라인 속(텍스트 → 잡음 → UNet 반복 → VAE)을 직접 써도 결과가 똑같다는 것을 봤다. 마지막으로 그렇게 만든 그림 6장을 **BLIP** 에 넣어 캡션 · 검색(ITM 정답 ≥ 99.65% · 나머지 0%) · VQA(맥주잔 3개)를 돌렸다.

📂 실습 노트북
- [`lecture/gan_mnist_dcgan.ipynb`](./lecture/gan_mnist_dcgan.ipynb) — 분별 vs 생성(PCA) · DCGAN 구조 · 30에포크 학습 · 손실 읽기 · 분류기로 평가 · 보간 · 원래 식 / 라벨 스무딩 비교 · 개선 모델 (자료 p.1~8, 필기 `GAN_실습`)
- [`lecture/stable_diffusion_turbo.ipynb`](./lecture/stable_diffusion_turbo.ipynb) — 확산 개념 · SD 부품 · 필기 SDXL-Turbo(⏳) · 🧪 sd-turbo : 토큰 · 단계 × guidance · negative_prompt · 파이프라인 직접 · image-to-image strength (필기 `stable_diffusion`)
- [`lecture/blip_retrieval_vqa.ipynb`](./lecture/blip_retrieval_vqa.ipynb) — BLIP 의 ITC · ITM · LM · 캡셔닝 · 검색 6×6 표 · 임베딩 직접 계산 · VQA · 답 후보 점수 (필기 `blip_실습`)

📊 실습 이미지 → [`sd_*.jpg`](./lecture/) 6장 (sd-turbo 로 만든 사람 없는 그림 · BLIP 입력)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모두 노트북과 같은 데이터 · 같은 시드로 실제 실행해 그림) + 수업 출력 `class_sdxl_turbo_outputs.jpg`
📖 수업 자료 → `생성망 모델 정리.pdf` **p.1~8** 전체 (분별 / 생성 모델 비교 · GAN 의 구조 · 판별자 / 생성자 학습 · 전체 학습 과정 · GAN 의 문제점 · GAN 을 개선한 모델) — PDF 는 올리지 않음
📝 필기 → [`GAN_실습`](./lecture/GAN_실습.ipynb) · [`stable_diffusion`](./lecture/stable_diffusion.ipynb) · [`blip_실습`](./lecture/blip_실습.ipynb) — 수업의 사람 사진(`rm.jpg` · `drinkers.jpg` · `ai_사진.jpg`)은 올리지 않고, 원본 노트북의 사람 사진 출력 5개는 지워서 올림

⚙️ **설치 · 실행** — `pip install torch torchvision scikit-learn diffusers transformers accelerate safetensors pillow matplotlib` → GAN(약 8분) → Stable Diffusion(약 8분 · sd-turbo 2.6GB) → BLIP(약 4분) 순서. 세 노트북 모두 CPU 2코어 · 메모리 8GB 에서 끝까지 실행 · 오류 0

> **출력 표시** — 표시 없음 = 실제 실행 · `🧪` sd-turbo 로 CPU 재현 · `⏳` SDXL-Turbo(GPU) 셀 · 실행 안 함 · `📼` 수업 출력을 옮김(비교용) · `📝` 고친 부분 · 보충

---

## 1. 분별 모델 vs 생성 모델 (자료 p.1~2)

```python
pca = PCA(n_components=30).fit(X26)                      # MNIST 2 · 6 → 30차원 특성 벡터 (자료의 '(2.0, 0.5)')
LogisticRegression().fit(F26[:, :2], y26)                # 분별 : 경계 p(y|x) → 정확도 0.923
mu, cov = F26[y26 == 2].mean(0), np.cov(F26[y26 == 2], rowvar=False)
pca.inverse_transform(rng.multivariate_normal(mu, cov, 8))   # 생성 : 분포 p(x|y) 에서 새 점 → 새 '2' 그림
```

![분별 모델 vs 생성 모델](./lecture/images/anim_01_discriminative_vs_generative.gif)

🎬 왼쪽 : 엉뚱한 가로 경계에서 시작한 로지스틱 회귀가 경사하강법으로 돌아 2 / 6 사이에 자리 잡는다 (정확도 0.520 → 0.923). 가운데 : 생성 모델은 각 숫자의 **분포(타원)** 를 배우고 그 안에서 새 점 ★ 을 뽑는다. 오른쪽 : ★ 을 픽셀로 되돌리면 학습 데이터에 없는 2 와 6 이 나온다 — 가우시안은 단순해서 흐릿하고, 이 분포를 **신경망으로 배우는 것이 GAN** 이다.

| | 분별 모델 | 생성 모델 |
|---|---|---|
| 배우는 것 | 클래스 사이의 **경계** — p(y∣x) | 데이터의 **분포** — p(x) · p(x∣y) |
| 할 수 있는 것 | 분류 | 분류 + **새 데이터 만들기** |
| 오늘의 예 | 로지스틱 회귀 · GAN 의 판별자 | 가우시안 · GAN 의 생성자 · 확산 모델 |

---

## 2. GAN — 생성자와 판별자를 번갈아 학습 (자료 p.3~6 · 필기)

```python
# [A] 판별자 : 진짜 → 0.9 (편측 라벨 스무딩) · 가짜 → 0
loss_D = criterion(netD(real), 0.9) + criterion(netD(fake.detach()), 0)   # detach : 생성자로 기울기 차단
# [B] 생성자 : 가짜를 판별자가 1 로 부르게 (-log D(G(z))) · optimizerG 만 step → 판별자 가중치는 그대로
loss_G = criterion(netD(fake), 1)
```

| 층 | 생성자 (31만 2,256개) | 판별자 (3만 6,544개) |
|---|---|---|
| 모양 | z (100, 1, 1) → 4×4 → 7×7 → 14×14 → **28×28** (`ConvTranspose2d` · tanh) | 28×28 → 14×14 → 7×7 → **1** (`Conv2d` · sigmoid) |

![GAN 학습](./lecture/images/anim_02_gan_training_epochs.gif)

🎬 왼쪽 : 같은 잡음 16개로 만든 그림이 학습 전의 회색 화면 → 에포크 1 의 서로 비슷한 얼룩 → 에포크 3 부터 숫자 모양 → 30에포크의 또렷한 숫자로 바뀐다. 오른쪽 위 : 생성자 손실은 1.53 → 1.27 로 내려가고 판별자 손실은 0.86 → 1.05 로 **올라간다** (점선 = 판별자가 반반 찍을 때의 값 1.386 · 0.693). 오른쪽 아래 : 판별자가 가짜에 매긴 확률 D(G(z)) 가 0.30 → 0.32, 진짜에 매긴 D(x) 가 0.67 → 0.575 로 서로 다가간다.

| 값 | 판별자가 구별 못 할 때(D = 0.5) | 이번 30에포크 | 📼 수업 15에포크 |
|---|---|---|---|
| 판별자 손실 | ln 4 = **1.386** | 0.86 → 1.05 | 0.42 → 0.90 |
| 생성자 손실 | ln 2 = **0.693** | 1.53 → 1.27 | 3.56 → 1.47 |

수업 실행은 처음에 판별자가 압도했고(에포크 2 의 G 손실 4.80 → 가짜에 매긴 확률 평균 약 1%), 이번 실행은 처음부터 팽팽했다 — 시드 없는 초기값 차이다. 두 실행 모두 '판별자 손실 ↑ · 생성자 손실 ↓' 의 같은 방향으로 움직였다. 필기 코드는 `epochs = 30` 인데 출력은 15에포크 기록이라 코드대로 30에포크를 돌렸다.

---

## 3. 평가와 GAN 의 문제점 실험 (자료 p.7)

**평가** — MNIST 로 따로 학습한 숫자 분류기(테스트 정확도 0.9825)로 생성 2,000장을 세었다.

| 지표 | 생성 2,000장 | 진짜 2,000장 |
|---|---|---|
| 숫자별 개수 (0~9) | 283 · **108** · 188 · 202 · 136 · 122 · 176 · 262 · 176 · **347** | 191 · 220 · 198 · 191 · 214 · 180 · 200 · 224 · 172 · 210 |
| 엔트로피 (최대 2.303) | 2.239 | — |
| 가장 가까운 학습 이미지까지 평균 거리 | 12.06 | 9.01 (처음 보는 테스트 그림) |

→ 10개 숫자를 다 만들어 **모드 붕괴는 없지만 9 에 쏠리고 1 이 적다**. 학습 그림과의 거리가 테스트 그림보다 멀어 **베낀 것도 아니다**.

**문제점 실험 (같은 시드 · 8에포크)**

| 실험 | D(x) | D(G(z)) | 엔트로피 | 1 의 개수 |
|---|---|---|---|---|
| A. 필기 설정 (−log D(G(z)) · 진짜 0.9) | 0.649 | 0.252 | 2.172 | 55 |
| B. GAN 원래 식 log(1 − D(G(z))) | 0.645 | 0.256 | 2.174 | 53 |
| C. 라벨 스무딩 없음 (진짜 1.0) | **0.714** | 0.288 | 2.156 | 49 |

- 원래 식은 판별자가 가짜를 쉽게 알아볼 때(D(G(z)) ≈ 0) 기울기가 D 만큼으로 작아진다 — 수업 에포크 2(≈ 0.008)라면 필기 식의 **약 120분의 1**. 이번 실행은 판별자가 압도하지 않아 A 와 B 가 거의 같았다.
- 스무딩을 빼면 D(x) 가 0.714 로 올라간다 — 0.9 타깃이 판별자의 과신을 줄인다는 것이 숫자로 보인다.
- 📝 자료 p.7 의 '생성자가 우월해지면 → 모드 붕괴' 는 '생성자가 **지금의 판별자를 속이기 쉬운 몇 가지 출력**으로 몰리는 현상'으로 보충했다. 판별자가 알아채면 다른 출력으로 옮겨 가고, 이 쫓고 쫓기기가 진동하는 손실로 나타난다.

---

## 4. GAN 을 개선한 모델 (자료 p.8)

| 분류 | 모델 | 발표 | 핵심 |
|---|---|---|---|
| 학습 안정화 | WGAN-GP | 2017.04 | 확률 대신 점수 · 바서슈타인 거리 · 기울기 벌점 |
| 학습 안정화 | LSGAN | 2016.11 (ICCV 2017) | BCE 대신 제곱 오차 |
| 조건부 생성 | CGAN | 2014 | 라벨을 G · D 에 함께 입력 |
| 조건부 생성 | ACGAN | 2016.10 (ICML 2017) | 판별자가 클래스도 맞힘 (**Auxiliary** — 자료의 Axiliary 는 오타) |
| 스타일 변환 | CycleGAN | 2017 | 짝 없는 두 묶음 사이 변환 · 순환 일관성 |
| 고해상도 | StyleGAN → 2 → 3 | 2018.12 (CVPR 2019) → 2019.12 → 2021 | 스타일 벡터를 층마다 주입 |

📝 자료의 'StyleGAN(2019년에 발표된 최신 모델)' 은 이후 StyleGAN2 · 3 이 나와 최신이 아니고, 지금 텍스트로 이미지를 만드는 주류는 다음 절의 **확산 모델**이다.

---

## 5. Stable Diffusion — 잡음을 조금씩 걷어 내는 생성 모델 (필기 `stable_diffusion`)

| 부품 | 하는 일 | sd-turbo (재현) |
|---|---|---|
| 토크나이저 + 텍스트 인코더 | 프롬프트 → 77토큰 → (1, 77, 1024) | OpenCLIP ViT-H 340.4M |
| UNet | 잠재 + 단계 t + 텍스트 → 잡음 예측 | 865.9M |
| 스케줄러 | 다음 잠재 계산 · 단계 간격 | EulerDiscrete (trailing) |
| VAE | 잠재 (4, 64, 64) ↔ 그림 512×512 (48분의 1) | 83.7M |

```python
emb, _ = pipe.encode_prompt(prompt, device, 1, False)              # 1) 텍스트 → 임베딩
lat = randn_tensor((1, 4, 64, 64), generator=g) * sched.init_noise_sigma   # 2) 시작 잡음
for t in sched.timesteps:                                          # 3) [999, 749, 499, 249]
    eps = pipe.unet(sched.scale_model_input(lat, t), t, encoder_hidden_states=emb).sample
    lat = sched.step(eps, t, lat).prev_sample
image = pipe.vae.decode(lat / pipe.vae.config.scaling_factor).sample   # 4) 잠재 → 그림 · 파이프라인 결과와 차이 0.0
```

![확산 과정](./lecture/images/anim_03_diffusion_forward_reverse.gif)

🎬 앞부분(정방향) : 여우 사진의 잠재에 $x_t = \sqrt{\bar\alpha_t}x_0 + \sqrt{1-\bar\alpha_t}\varepsilon$ 로 잡음을 섞으면 t=999 에서 그림 비율이 0.068 만 남는다 (오른쪽 곡선의 점). 뒷부분(역방향) : sd-turbo 가 순수한 잡음에서 4단계로 잡음을 걷는다. 가운데 '예상 완성본' 은 **첫 단계부터 이미 여우** — Turbo 가 1단계로 충분한 이유다.

📝 필기 `prompt1 ="prompt='Lobster … quality'"` 는 문자열 안에 `prompt='` 가 남아 **토큰이 30개(고치면 26개)** 였고, `image2` 를 만드는 셀이 없었으며, `plt.savefig` 는 생성 그림(512×512)이 아니라 축 · 여백이 들어간 640×480 그림판을 저장한다 → `image.save()`.

---

## 6. 설정 실험 — 단계 수 · guidance · negative_prompt · strength (🧪 sd-turbo)

![단계 수 × guidance · strength](./lecture/images/anim_04_steps_guidance_strength.gif)

🎬 앞부분 : 같은 프롬프트 · 시드로 단계 {1, 4, 20} × guidance {0, 7.5} 6장 — 막대는 밝기 표준편차(대비). guidance 7.5 가 되면 표준편차가 약 102 로 뛰고 색이 타 버린다. 뒷부분 : image-to-image 에서 strength 를 0.25 → 1.0 으로 올리면 입력과의 픽셀 차이(MAE)가 15.5 → 67.2 로 커지며 사진이 수채화로 바뀐다.

| 설정 | 시간 | 밝기 표준편차 · 채도 | 결과 |
|---|---|---|---|
| **1단계 · g 0 (모델 카드 권장)** | 6.2초 | 52 · 0.21 | 자연스러운 사진 |
| 20단계 · g 0 | 25.5초 | 83 · 0.36 | 털 · 가지가 지나치게 날카로움 |
| **20단계 · g 7.5 (필기)** | 40.4초 | 102 · 0.41 | 과포화 · 과선명 |

- Turbo(ADD 증류)는 **CFG 없이 1~4단계**로 결과를 내도록 학습되었다. 필기 주석의 '기본값 7.5' 는 SD 1.x/2.x 기준이고 **SDXL 파이프라인 기본값은 5.0** 이다.
- guidance 0 · 1 에서는 negative_prompt 를 넣어도 잠재 차이가 **0.0** (CFG 는 guidance > 1 일 때만 켜짐) · 2.0 부터 반영된다. 필기 주석의 negative_prompt 는 83토큰이라 77 을 넘는 6토큰은 잘린다.
- image-to-image 의 실제 단계 = `int(steps × strength)` — 필기 `20 × 0.1` 은 **2단계**(t = 99, 49)만 돌고, `4 × 0.1` 은 0단계라 오류가 난다.

---

## 7. BLIP — 캡셔닝 · 이미지-텍스트 검색 · VQA (필기 `blip_실습`)

| 과제 | 모델 | 이번 결과 | 📼 수업 |
|---|---|---|---|
| 캡셔닝 | `blip-image-captioning-base` 224.0M | 6장 모두 대상을 맞힘 · `croissant` → `croiso` | a picture of a man with blonde hair |
| ITM | `blip-itm-base-coco` 223.7M | 사람 없는 그림에 `people gathered …` → 0.00~0.02% · 맥주 two / three 문장 둘 다 99.99% | 최고 37.31% (50% 미만 = 모두 불일치) |
| ITC | 같은 모델 `use_itm_head=False` | 0.31~0.56 · 순위용 | 0.37~0.40 |
| VQA | `blip-vqa-base` 361.2M | 맥주잔 3 · 벽 brick · 계절 winter · 사람 있나? → 6장 모두 no | smiling · shirt |

![ITC · ITM 검색 표](./lecture/images/anim_05_blip_itc_itm_matrix.gif)

🎬 그림 6장 × 문장 6개의 표를 한 칸씩 채운다. ITC(왼쪽)는 정답 칸이 행마다 가장 높지만 대각선 평균 0.52 vs 나머지 0.18 로 차이가 크지 않고, ITM(오른쪽)은 정답 칸만 99.65% 이상 · 나머지는 0.00% 로 또렷하다 — 문장을 읽으며 이미지를 직접 들여다보기(cross-attention) 때문이다.

- ITC 는 이미지 · 문장을 따로 인코딩하므로 벡터를 미리 계산해 두면 행렬 곱 한 번 — 직접 계산한 값이 `use_itm_head=False` 와 **차이 0** 이고 3.5초 (쌍마다 돌린 ITM + ITC 는 40초). 실제 검색은 **ITC 로 후보 → ITM 으로 재순위**.
- ITM 은 '무엇이 있나' 에 민감하지만 **개수(two / three)는 못 가른다** — 같은 그림에 VQA 로 'How many glasses?' 를 물으면 **3** 을 맞힌다(후보 손실 three 2.54 < two 2.90).
- `croiso` 는 길이 문제가 아니다(`max_new_tokens=40` 에서도 같음) : `croissant` = `cr` + `##ois` + `##sant` 인데 디코더가 `##o` 를 골랐다 — WordPiece 조각을 잘못 이은 것.
- 📝 VQA 주석 `30522: [Decode]` → 답 디코더의 시작 토큰 **`[DEC]`** — 토크나이저 사전(30,522개 = 0~30521)에는 없고 모델 설정 `bos_token_id` 로만 존재 (모델 사전 30,524).

---

## 정리

| | GAN | 확산 모델 (SD-Turbo) | BLIP |
|---|---|---|---|
| 방향 | 잡음 → 그림 | 텍스트 + 잡음 → 그림 | 그림 → 텍스트 · 점수 · 답 |
| 핵심 구조 | 생성자 ↔ 판별자 경쟁 | 텍스트 인코더 · UNet · 스케줄러 · VAE | ViT + BERT 계열 (ITC · ITM · LM) |
| 오늘 확인한 숫자 | D 손실 0.86 → 1.05 · 9 쏠림 · 1 부족 | 권장 1단계 6.2초 vs 필기 설정 40.4초 · 직접 반복 = 파이프라인 | ITM 대각선 ≥ 99.65% · VQA 개수 3 |
| 주의할 점 | 손실이 0 에 가깝다고 좋은 게 아님 · 모드 쏠림 | Turbo 는 guidance 0 · 1~4단계 · `steps × strength ≥ 1` | ITM < 50% 면 '불일치' · 개수는 VQA 로 |

## 🔁 복습

**필기 · 수업 자료에서 고친 부분**
- [x] GAN 필기 : 생성자 `forward` 의 `view(-1, 100, 1, 1)` → `self.z_dim` · 코드 30에포크 vs 출력 15에포크 → 코드대로 실행 · 시드 고정 · 주석 'tanh 수치 정류' → -1~1 을 0~1 로 되돌리기
- [x] 자료 p.1 '특성 백터' → 벡터 · p.2 'fakel' → fake · 분별 = 경계 p(y∣x) / 생성 = 분포 p(x) 보충
- [x] 자료 p.6 '에포크마다 D → G' 의사 코드 → 실제로는 **미니배치마다** 번갈아
- [x] 자료 p.7 모드 붕괴 원인 보충 · p.8 'Axiliary' → Auxiliary · 'StyleGAN 2019년 최신 모델' → 2018.12 공개 · 이후 StyleGAN2 / 3 · 지금 주류는 확산 모델
- [x] SD 필기 : `prompt1` 안의 `prompt='` 제거(토큰 30 → 26) · `image2` 생성 셀 추가 · 20단계 · guidance 7.5 → Turbo 권장 1단계 · 0.0 · '기본값 7.5' → SDXL 은 5.0 · `plt.savefig` → `image.save` · `torch_dtype` → `dtype`(diffusers 0.43) · image-to-image 를 `from_pipe` 로 · accelerate · load_image 설명 보충
- [x] BLIP 필기 : `drive.mount` 삭제 · `intial_text` → `initial_text` · `.convert("RGB")` · 텐서 통째 출력 → 모양만 · '가장 일치(37%)' 해석 → 50% 미만은 불일치 · `30522: [Decode]` → `[DEC]` (토크나이저 밖)

**직접 해본 것**
- MNIST 2 / 6 를 PCA 30차원으로 줄여 로지스틱 회귀(분별)와 클래스별 가우시안(생성)을 같은 특성으로 비교
- 생성자 단계 뒤 판별자 가중치가 하나도 안 바뀌는 것 확인 · 숫자 분류기로 생성 분포 · 엔트로피 · 가장 가까운 학습 이미지 거리 측정 · 잠재 공간 보간
- 원래 식(minimax) · 라벨 스무딩 없음을 같은 시드로 비교
- sd-turbo 로 단계 × guidance 6가지 · negative_prompt 무시 조건 · 같은 시드 재현 · 파이프라인을 직접 써서 결과 비교 · 정방향 잡음 · strength 와 실제 단계 수
- SD 로 만든 그림을 BLIP 으로 캡션 · 검색 · 질문 — 텍스트 → 그림 → 텍스트 한 바퀴 · ITC 임베딩 직접 계산 · VQA 답 후보 점수

**막혔던 부분 / 질문**
- [ ] 이번 DCGAN 은 9 를 많이, 1 을 적게 만든다 — 에포크를 늘리면 고르게 될까, CGAN 처럼 라벨을 주면 해결될까? (자료 p.8)
- [ ] WGAN-GP 의 '점수' 판별자는 손실이 어떻게 생겼고, 오늘의 기준값(1.386)처럼 읽을 수 있는 값이 있을까?
- [ ] 일반 SD(예 : SD 2.1)는 첫 단계의 예상 완성본이 얼마나 흐릿할까 — Turbo 와 같은 그림으로 비교해 보기
- [ ] 수업의 image-to-image 결과(strength 0.1)가 얼굴을 꽤 바꾼 이유가 guidance 7.0 때문인지 확인 (오늘은 사람 사진 대신 여우로만 확인)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- GAN 원 논문 — [Goodfellow et al., 2014](https://arxiv.org/abs/1406.2661) · DCGAN — [Radford et al., 2015](https://arxiv.org/abs/1511.06434) · 라벨 스무딩 — [Salimans et al., 2016](https://arxiv.org/abs/1606.03498)
- [PyTorch DCGAN 튜토리얼](https://docs.pytorch.org/tutorials/beginner/dcgan_faces_tutorial.html) · [`nn.ConvTranspose2d`](https://docs.pytorch.org/docs/stable/generated/torch.nn.ConvTranspose2d.html) · [`nn.BCELoss`](https://docs.pytorch.org/docs/stable/generated/torch.nn.BCELoss.html)
- 개선 모델 — [WGAN-GP](https://arxiv.org/abs/1704.00028) · [LSGAN](https://arxiv.org/abs/1611.04076) · [CGAN](https://arxiv.org/abs/1411.1784) · [ACGAN](https://arxiv.org/abs/1610.09585) · [CycleGAN](https://arxiv.org/abs/1703.10593) · [StyleGAN](https://arxiv.org/abs/1812.04948) · [StyleGAN2](https://arxiv.org/abs/1912.04958) · [StyleGAN3](https://arxiv.org/abs/2106.12423)
- 확산 모델 — [DDPM](https://arxiv.org/abs/2006.11239) · [Latent Diffusion (Stable Diffusion)](https://arxiv.org/abs/2112.10752) · [Classifier-Free Guidance](https://arxiv.org/abs/2207.12598) · [Adversarial Diffusion Distillation (Turbo)](https://arxiv.org/abs/2311.17042)
- 모델 카드 — [SDXL-Turbo](https://huggingface.co/stabilityai/sdxl-turbo) · [SD-Turbo](https://huggingface.co/stabilityai/sd-turbo) · [diffusers image-to-image 문서](https://huggingface.co/docs/diffusers/using-diffusers/img2img)
- BLIP — [Li et al., 2022](https://arxiv.org/abs/2201.12086) · [transformers BLIP 문서](https://huggingface.co/docs/transformers/model_doc/blip) · [blip-image-captioning-base](https://huggingface.co/Salesforce/blip-image-captioning-base) · [blip-itm-base-coco](https://huggingface.co/Salesforce/blip-itm-base-coco) · [blip-vqa-base](https://huggingface.co/Salesforce/blip-vqa-base)
- 데이터 — [MNIST (torchvision)](https://docs.pytorch.org/vision/stable/generated/torchvision.datasets.MNIST.html)
