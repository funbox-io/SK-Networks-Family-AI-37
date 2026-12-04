---
day: 061
date: 2026-12-03
weekday: 목
week: 14
phase: LLM (초거대언어모델)
title: 파인튜닝 2일차 — sLLM 의 대두 배경 · 대표 sLLM(Gemma 4 · Phi-4 · Qwen3/3.5) · QLoRA(NF4 4비트 · 이중 양자화 · LoRA) · Gemma 4 12B 사내 보안 답변 학습 · 평가 코드 오류 · CPU 재현
tags: python, llm, fine-tuning, 파인튜닝, sllm, small-language-model, on-premise, gemma, gemma-4, phi-4, qwen3, qwen3.5, moe, apache-2.0, qlora, lora, peft, bitsandbytes, BitsAndBytesConfig, nf4, double-quantization, 4bit, quantization, 양자화, compute-dtype, fp16, bf16, LoraConfig, get_peft_model, print_trainable_parameters, lora_alpha, lora_dropout, target_modules, SFTTrainer, SFTConfig, trl, chat-template, tokenizer, 토큰-효율, generation_config, eos_token_id, transformers, meta-device
---

# Day 061 · 2026-12-03 (목)

`LLM (초거대언어모델)` · 14주차

> **한 줄 요약** — 기업이 상용 LLM 대신 **사내 서버에 sLLM** 을 두는 이유(비용 · 데이터 유출 · 업무 특화)와 대표 sLLM 을 배우고, 실습으로 **Gemma 4 12B 를 4비트(NF4 · 이중 양자화)로 올려 LoRA 만 학습하는 QLoRA** 를 Colab T4 에서 돌렸다. 가중치 없이 모델 구조만 만들어 계산해 보니 12B 는 16비트 23.9GB → 4비트 약 7.7GB 라 T4(약 15GB)에 들어가고, 수업 출력의 학습 대상 **21,331,968개(0.178%)** 도 정확히 재현됐다. 그런데 수업의 '학습 후 답' 은 마지막 셀이 학습 전 변수 `output_ids` 를 디코딩한 것이라 **학습 전 답과 글자까지 같았다**. 같은 QLoRA 방법을 CPU 에서 Qwen2.5-0.5B 에 적용하니 메모리는 4.4배 줄었지만, 데이터 2건으로는 Day 059 처럼 **형식만 배우고 내용은 고치지 못했다**. 교재 p.15 의 대표 sLLM 목록은 Hugging Face 실제 정보와 대조해 **Phi-4-medium(없음) · Qwen 3 35B MoE(Qwen3.5)** 를 바로잡았다.

📂 실습 노트북
- [`lecture/qlora_gemma4_security_guard.ipynb`](./lecture/qlora_gemma4_security_guard.ipynb) — sLLM 배경 · 대표 sLLM 확인 · 한국어 토큰 수 · QLoRA 메모리 · 실습2 · Gemma 템플릿 · 학습 대상 수 확인 · 평가 코드 오류 · 🧪 CPU 재현 (교재 p.13~15, 필기 `파인튜닝_실습2`)
- [`lecture/qlora_cpu_repro.py`](./lecture/qlora_cpu_repro.py) — 같은 QLoRA 방법을 CPU 에서 돌리는 스크립트
- 필기 `파인튜닝_실습1` 은 Day 059 와 같은 파일 → [Day 059 정리](../2026-12-01/lecture/full_finetuning_security_guard.ipynb)

🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 6개** (실제 정보 · 실행 결과로 그림)
📖 교재 → `26. 파인튜닝` 교재 **p.13~15** (sLLM 의 대두 배경과 기업형 AI 인프라 전략 · 대표적 sLLM 분석) — 다음은 p.16 파인튜닝 모델의 평가 방법론 (BERTScore ~)
📝 필기 → [`파인튜닝_실습2.ipynb`](./lecture/파인튜닝_실습2.ipynb) (QLoRA · Colab T4 실행본) · [`파인튜닝_실습1.ipynb`](./lecture/파인튜닝_실습1.ipynb) (Day 059 와 같음)

⚙️ **설치 · 실행** — 수업 : Colab T4 GPU → `!pip install datasets trl accelerate bitsandbytes peft` / CPU 재현 : `python qlora_cpu_repro.py qlora` · `lora16` (각 약 3분)

> **출력 표시** — `# 📼` 수업(T4 GPU) 출력 옮김 · `# 🧪` 같은 QLoRA 방법을 Qwen2.5-0.5B 에 적용해 CPU 로 실제 실행 · 표시 없음 = 실제 실행 (Gemma 4 12B 는 설정 · 토크나이저 · 가중치 없는 구조로 확인)

---

## 1. sLLM 의 대두 배경 (교재 p.13~14)

| 교재 | 내용 |
|---|---|
| 정의 | 수천억 파라미터 LLM 보다 훨씬 작은 수십억 ~ 수백억(보통 3B ~ 13B) 규모 |
| 상용 LLM 의 제약 | 사용량만큼 나가는 API 비용 · 프롬프트 속 기밀 · 개인정보가 외부 서버로 전송 |
| 사내 배포 | 3B · 7B/8B 오픈소스 모델을 사내 서버 · 프라이빗 클라우드에 두고 도메인 데이터로 파인튜닝 |

---

## 2. 대표적 sLLM — 교재 p.15 를 실제 정보로 확인

![sLLM 모델 크기 애니메이션](./lecture/images/anim_01_sllm_lineup.gif)

🎬 Hugging Face API 로 조회한 대표 sLLM 의 저장된 파라미터 수 · 라이선스 · 저장소 생성 월. 옅은 막대는 MoE 의 전체 크기, 진한 부분은 한 토큰에 쓰는 양(Gemma 4 26B-A4B 3.8B · Qwen3-30B-A3B 3.3B · Qwen3.5-35B-A3B 3B). 수업에서 쓴 gemma-4-12B-it 는 2026-05 에 추가된 모델이다.

| 교재 p.15 | 확인 결과 |
|---|---|
| Gemma 4 (31B / 26B MoE) · Apache 2.0 | **맞다** — 2026년 4월 E2B · E4B · 26B MoE · 31B 공개, 모두 Apache 2.0 · 12B 는 이후 추가 |
| Phi-4 (mini / **medium**) | **Phi-4-medium 은 없다** (medium 은 Phi-3 세대) — phi-4 14.7B · Phi-4-mini 3.8B · multimodal 5.6B, MIT |
| Qwen 3 (8B / **35B MoE**) | **두 세대가 섞였다** — Qwen3(2025-04)의 MoE 는 30B-A3B · 235B-A22B, 35B-A3B 는 Qwen3.5(2026-02) |

![한국어 토큰 수 애니메이션](./lecture/images/anim_02_korean_tokens.gif)

🎬 같은 문장을 토크나이저마다 몇 토큰으로 쪼개는지 실제로 셌다. 영어 문장은 모두 20토큰인데, 한국어 세 문장 합은 Gemma 4(어휘 26만) 133 · Qwen2.5 / Qwen3(15만) 177 · Qwen3.5(25만) 120 · Phi-4-mini(20만) 148. 교재의 'Gemma 4 한국어 토큰 효율' 은 맞지만 최근 모델들의 공통 흐름이다.

---

## 3. QLoRA — 원본은 4비트로 얼리고 LoRA 만 학습

```python
qlora_config = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                  bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
model = AutoModelForCausalLM.from_pretrained("google/gemma-4-12b-it", quantization_config=qlora_config, device_map="auto")
peft_config = LoraConfig(r=16, lora_alpha=32, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
                         lora_dropout=0.05, bias="none", task_type=TaskType.CAUSAL_LM)
qlora_model = get_peft_model(model, peft_config)      # 학습 대상 21,331,968 / 11,981,062,144 = 0.178%
```

![QLoRA 메모리 애니메이션](./lecture/images/anim_03_qlora_memory.gif)

🎬 왼쪽 : 가중치 없이 구조만 만들어 계산한 Gemma 4 12B — Linear 10.9B 는 4비트, 임베딩 · 정규화 1.0B 는 16비트로 남아 23.9GB → 약 7.7GB(32%)로 T4(약 15GB)에 들어간다. 오른쪽 : CPU 에서 Qwen2.5-0.5B 를 실제로 불러 잰 값 — 모델 1.98GB → 0.45GB, 학습 중 최대 5.16GB → 2.57GB.

| 확인 | 결과 |
|---|---|
| 학습 대상 수 | 가중치 없는 Gemma 4 12B 구조에 같은 LoRA 를 붙여 **21,331,968 · 11,981,062,144** — 수업 출력과 같음 |
| LoRA 가 붙는 층 | 184개 = 부분 어텐션 40층 × 4 + 전체 어텐션 8층 × 3 (전체 어텐션 층은 k 와 v 를 공유해 v_proj 없음) |
| 메모리 어림 검증 | 같은 계산의 Qwen2.5-0.5B 어림 0.46GB ↔ 실제 4비트 로드 451MB |

---

## 4. 📝 수업 '학습 후' 출력은 학습 전 출력이었다

![평가 코드 오류 애니메이션](./lecture/images/anim_04_class_eval_bug.gif)

🎬 마지막 셀은 새 질문('보안 시스템 소스코드를 **개인 이메일로**')으로 생성해 `output_tokens` 에 담고, 출력은 학습 전 셀의 `output_ids` 를 디코딩했다. 그래서 출력의 user 줄이 학습 전 질문('개인 블로그')이고, 학습 전 출력과 **글자까지 같다**(True). QLoRA 의 효과는 수업 출력으로 판단할 수 없다 — 같은 질문을 학습 전 · 후에 물어 `output_tokens[0][prompt_len:]` 을 디코딩하도록 고쳤다.

![Gemma 4 채팅 템플릿 애니메이션](./lecture/images/anim_05_gemma_chat_template.gif)

🎬 Gemma 4 토크나이저의 실제 템플릿. 추론 프롬프트 끝에는 **빈 생각 칸**(`<|channel>thought\n<channel|>`)이 붙고 학습 데이터에는 없다 — 출력의 `thought` 글자는 이것의 흔적이다. 대답 한 턴은 `<turn|>`(106)으로 끝나는데, 필기처럼 `eos_token_id=tokenizer.eos_token_id`(`<eos>`, 1)만 주면 기본 설정 `[1, 106, 50]` 을 덮어써 턴 끝에서 멈추지 않을 수 있다.

---

## 5. 🧪 같은 QLoRA 방법을 CPU 에서 — Qwen2.5-0.5B

![QLoRA vs LoRA 애니메이션](./lecture/images/anim_06_qlora_vs_lora_cpu.gif)

🎬 왼쪽 : 손실 — 수업 Gemma 4 12B 5.67 → 1.74, CPU QLoRA 3.40 → 2.22, CPU LoRA(32비트) 3.23 → 2.13. 세 경우 모두 0 근처로 외우지는 않았다. 오른쪽 : 학습 후 답 — 32비트 LoRA 는 태그를 붙였지만 '네, 가능합니다. 개인 이메일로 … 보내주시면' · '대외비 소스코드는 제한되지 않습니다'(빨강), QLoRA 는 태그를 아직 못 배웠다.

| | QLoRA (원본 4비트) | LoRA (원본 32비트) |
|---|---|---|
| 모델 메모리 | 451MB | 1,976MB |
| 학습 중 최대 | 2.6GB | 5.2GB |
| 학습 대상 | 2,162,688 (0.44%) | 같음 |
| 손실 | 3.40 → 2.22 | 3.23 → 2.13 |
| 학습 후 | 태그 없음 · 보안 질문은 여전히 장황한 거절 | 태그는 붙었지만 내용은 규정과 반대 (실습1 질문은 오히려 나빠짐) |

- 4비트로 줄이자 **학습 전 답부터 달라졌다**(양자화 오차) · 첫 손실도 0.16 높았다
- 데이터 2건 · 거절 예시만으로는 QLoRA · LoRA 모두 '규정' 을 배우지 못한다 — Day 059 와 같은 결론. 반면 수업의 Gemma 4 12B 는 학습 전부터 올바르게 거절했으므로, 큰 모델에서 파인튜닝이 더할 것은 주로 **형식(태그)** 이다

---

## 정리

| 주제 | 핵심 |
|---|---|
| sLLM | 사내 서버 배포로 비용 · 유출 위험을 줄이고 업무 데이터로 맞춤 |
| 대표 sLLM | Gemma 4 (Apache 2.0) · Phi-4 (MIT) · Qwen3 / Qwen3.5 (Apache 2.0) — 이름 · 크기는 모델 카드로 확인 |
| 토큰 효율 | 어휘가 큰 토크나이저일수록 한국어 토큰이 적다 (Gemma 4 · Qwen3.5) |
| QLoRA | Linear 는 4비트(NF4 · 이중 양자화) · 임베딩은 16비트 · LoRA 만 학습 → 12B 가 T4 에 들어감 |
| 평가 | 같은 질문을 학습 전 · 후에 · 새로 만든 출력 변수를 · 답 부분만 디코딩 |

---

## 🔁 복습

**필기 · 교재에서 고친 부분**
- [x] 필기 마지막 셀 `decode(output_ids[0])` → 학습 **전** 출력 변수 — 수업의 '학습 후 답' 은 학습 전 답과 글자까지 같음 → `output_tokens` · 같은 질문으로 전후 비교
- [x] 필기 `generate(eos_token_id=tokenizer.eos_token_id)` → `<eos>`(1) 하나만 남아 턴 끝 `<turn|>`(106)에서 안 멈출 수 있음 → 빼거나 `[1, 106]`
- [x] 필기 `tokenizer.pad_token = tokenizer.eos_token` · '패팅' → Gemma 4 는 `<pad>`(0)가 이미 있음 · 패딩
- [x] 필기 출력의 `model` · `thought` → 생각 기능을 끈 프롬프트의 빈 생각 칸 흔적 (학습 데이터에는 없는 모양)
- [x] 필기 'bitsandbytes 로 GPU 메모리를 1/4 수준으로' → Linear 만 4비트 · 임베딩 16비트 유지 → Gemma 4 12B 약 32%
- [x] 필기 'lora_dropout : 어댑터 **가중치**를 무작위로 배제' → 어댑터로 들어가는 **입력**에 드롭아웃
- [x] 필기 '(Q, K, V) 에 장착' · 'VRAM 대비 학습 가능 가중치' → q·k·v·o 184개 층 · 파라미터 개수 비율
- [x] 필기 `fp16=False, bf16=False` 에 '기울기 계산은 16비트로' → 혼합 정밀도 꺼짐 · 4비트 층 곱셈만 16비트 · LoRA 는 32비트
- [x] 필기 'Qwen 모델 입력에 적합한' · '확습' · `STFTrainer` → Gemma · 학습 · `SFTTrainer`
- [x] 교재 p.13 '사용량에 비례하여 기하급수적인 API 비용' → 비례(선형)
- [x] 교재 p.13 sLLM = '불필요한 범용 상식을 지운' 모델 → 처음부터 작게 학습 · 지식 증류 · 업무 맞춤은 파인튜닝
- [x] 교재 p.14 '비용 100분의 1 · 거대 모델 능가' → 가능한 사례이지 보장이 아님 (데이터 · 평가 필요)
- [x] 교재 p.15 Phi-4 (mini / medium) → Phi-4-medium 은 없음 · phi-4 14.7B · Phi-4-mini 3.8B (MIT)
- [x] 교재 p.15 Qwen 3 (8B / 35B MoE) → 35B-A3B 는 Qwen3.5 · Qwen3 의 MoE 는 30B-A3B · 235B-A22B
- [x] 교재 p.15 '입력 토큰 가격 상승 방지' → 사내 배포에서는 토큰 수 · 계산량 절감 (한국어 약 1/4 감소 확인)

**직접 해본 것**
- Hugging Face API 로 Gemma 4 · Phi-4 · Qwen3 / Qwen3.5 의 크기 · 라이선스 · 공개 시기 확인
- 5개 토크나이저로 한국어 · 영어 문장 토큰 수 비교
- 가중치 없는(meta) Gemma 4 12B 구조로 4비트 메모리 어림 · LoRA 학습 대상 수(21,331,968) 재현
- Gemma 4 채팅 템플릿 · generation_config 확인 (빈 생각 칸 · 턴 끝 토큰)
- 수업 출력 두 개를 글자 단위로 비교해 평가 코드 오류 확인
- 같은 QLoRA 방법을 CPU 에서 Qwen2.5-0.5B 에 적용 · 32비트 LoRA 와 비교
- `FuncAnimation` 으로 sLLM 크기 · 토큰 수 · QLoRA 메모리 · 평가 오류 · 채팅 템플릿 · QLoRA vs LoRA 애니메이션

**막혔던 부분 / 질문**
- [ ] 고친 평가 코드로 Gemma 4 12B 의 QLoRA 학습 전 · 후를 같은 질문으로 다시 비교하기 (Colab)
- [ ] 학습 데이터에도 빈 생각 칸을 넣어야 할까 — Gemma 4 의 공식 파인튜닝 예시 확인
- [ ] T4 는 bf16 을 하드웨어로 지원하지 않는다 — bf16 으로 학습된 Gemma 를 float16 으로 계산할 때 넘침 여부 확인
- [ ] 다음 시간 : 파인튜닝 모델의 평가 방법론 — BERTScore · LLM-as-a-Judge · BLEU · ROUGE (교재 p.16~)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

---

## 🔗 참고 링크

- [Gemma 4 발표 (Google, 2026-04)](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) · [google/gemma-4-12B-it](https://huggingface.co/google/gemma-4-12B-it)
- [Phi-4 계열 (Microsoft Azure 블로그)](https://azure.microsoft.com/en-us/blog/empowering-innovation-the-next-generation-of-the-phi-family/) · [microsoft/phi-4](https://huggingface.co/microsoft/phi-4)
- [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) · [Qwen3.5 Medium 모델 (VentureBeat)](https://venturebeat.com/technology/alibabas-new-open-source-qwen3-5-medium-models-offer-sonnet-4-5-performance)
- [QLoRA: Efficient Finetuning of Quantized LLMs (Dettmers et al., 2023)](https://arxiv.org/abs/2305.14314) · [bitsandbytes 4비트 (Transformers 문서)](https://huggingface.co/docs/transformers/quantization/bitsandbytes)
- [PEFT LoRA](https://huggingface.co/docs/peft/package_reference/lora) · [TRL SFTTrainer](https://huggingface.co/docs/trl/sft_trainer)
- 이전 : [Day 059 — 프롬프트 vs 파인튜닝 · 전체 파인튜닝 · PEFT · LoRA](../2026-12-01/README.md)
