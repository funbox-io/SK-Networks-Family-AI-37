---
day: 059
date: 2026-12-01
weekday: 화
week: 14
phase: LLM (초거대언어모델)
title: 파인튜닝 1일차 — 프롬프트 엔지니어링 vs 파인튜닝 · 전체 파인튜닝 · PEFT · LoRA · QLoRA · Qwen2.5-0.5B 사내 보안 답변 SFT (CPU 재현 · 암기 · 망각) / MCP 2일차 — 멀티 서버 + LangGraph 오케스트레이터
tags: python, llm, fine-tuning, 파인튜닝, full-fine-tuning, peft, lora, qlora, low-rank, quantization, 4bit, fp16, bf16, mixed-precision, sft, SFTTrainer, SFTConfig, trl, transformers, peft-library, datasets, qwen, qwen2.5, sllm, apply_chat_template, generate, greedy, temperature, catastrophic-forgetting, overfitting, memorization, in-context-learning, few-shot, tokens, adafactor, adamw, gradient-checkpointing, mcp, multi-server, MCPAdapter, langgraph, supervisor, pydantic-ai, AsyncSqliteSaver
---

# Day 059 · 2026-12-01 (화)

`LLM (초거대언어모델)` · 14주차

> **한 줄 요약** — 새 교재 `26. 파인튜닝` 에서 **입력을 바꾸는 프롬프트 엔지니어링**과 **가중치를 바꾸는 파인튜닝**, 원본은 얼리고 1% 미만만 학습하는 **PEFT**(추가형 · 선택형 · 재매개변수화)와 그 대표인 **LoRA**(4000×4000 → 0.4%) · 원본을 4비트로 줄이는 **QLoRA** 를 배웠고, 실습으로 Qwen2.5-0.5B 를 보안 답변 **2건 · 10에폭**으로 전체 파인튜닝했다. 같은 학습을 CPU 에서 다시 돌려 다른 질문에도 물어보니, 모델은 규정이 아니라 **학습 문장 2개를 외웠고**(손실 3.23 → 0.04) 허용 질문에 **'비인가 원격 제어 프로그램을 설치해도 됩니다'** 라고 답했으며 파이썬 정렬 설명도 틀려졌다. 답변 토큰에만 손실을 걸면 질문 문장을 이어 쓰는 현상은 사라졌지만 암기 · 과잉 거절은 그대로였고, 같은 데이터의 LoRA(0.89%)는 형식만 배우고 일반 능력은 지켰다. '연산량 99.6% 절감' 은 실측해 보니 메모리(학습 대상 · 옵티마이저) 이야기였고 계산 시간은 약 1/3 만 줄었다. 오후에는 MCP 멀티 서버 클라이언트를 완성해, 체크포인터가 **앞 턴의 조사 자료를 복원해 2턴째 조사를 건너뛰는** 문제를 찾아 고쳤다.

📂 실습 노트북
- [`lecture/full_finetuning_security_guard.ipynb`](./lecture/full_finetuning_security_guard.ipynb) — 프롬프트 vs 파인튜닝 · 메모리 · LoRA 직접 구현 · 99.6% 실측 · QLoRA · 실습1 · 🧪 CPU 재현 · 🧪 LoRA 비교 (파인튜닝 교재 p.1~12, 필기 `파인튜닝_실습1`)
- [`lecture/mcp_multiserver_orchestrator.ipynb`](./lecture/mcp_multiserver_orchestrator.ipynb) — 서버 2개 · 도구 이름 접두사 · 클라이언트 완성 · 🧪 2턴 실행 (Agent 교재 p.174~177, 필기 `multiserver_client.py`)
- [`lecture/finetune_cpu_repro.py`](./lecture/finetune_cpu_repro.py) · [`lecture/multiserver_client_completed.py`](./lecture/multiserver_client_completed.py) — 터미널에서 돌리는 재현 · 완성 스크립트

🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 7개** (모두 실제 실행 결과로 그림)
📖 교재 → `26. 파인튜닝` 교재 **p.1~12** (과정 소개 · 프롬프트 엔지니어링과 파인튜닝의 차이 · 인컨텍스트 러닝 · 파라메트릭 지식 · 4대 지표 비교 · 전체 파인튜닝과 파괴적 망각 · PEFT/LoRA · 로우랭크 재매개변수화 · QLoRA) + 수업 자료 `LoRA 개념.pdf` / `AI Agent` 교재 v2 **p.174~177** (멀티 서버 + LangGraph 통합) — 다음은 파인튜닝 교재 p.13 sLLM 의 대두 배경
📝 필기 → [`파인튜닝_실습1.ipynb`](./lecture/파인튜닝_실습1.ipynb) (Colab T4 실행본) · [`multiserver_client.py`](./lecture/multiserver_client.py) (진행 중) · `client_architecture.py` · `tool_server_architecture.py` (Day 058 과 같은 파일)

⚙️ **설치 · 실행** — 파인튜닝 : Colab T4 GPU (`datasets trl accelerate`) / CPU 재현 `python finetune_cpu_repro.py full|lora` (메모리 6GB) · MCP : `"mcp>=2.0.0" "langchain[mcp]>=1.4.0"` + `langgraph-checkpoint-sqlite` `pydantic-ai-slim[openai]` `langchain-tavily` → `python multiserver_client_completed.py` (키가 없으면 모의 서버)

> **출력 표시** — `# 📼` 수업(T4 GPU) 출력 옮김 · `# ⏳` GPU · 키가 필요해 비어 있는 셀 · `# 🧪` CPU 재현 / 모의 서버 · 규칙 supervisor 로 실제 실행 · 표시 없음 = 실제 실행

---

## 1. 프롬프트 엔지니어링 vs 파인튜닝 (교재 p.3~8)

| | 프롬프트 엔지니어링 | 파인튜닝 |
|---|---|---|
| 가중치 | 동결 — 입력 문맥에 따라 활성화만 바뀜 (인컨텍스트 러닝) | 도메인 데이터로 손실을 줄이도록 **영구 수정** (파라메트릭 지식) |
| 비용 | 초기 비용 낮음 · 매 호출 긴 입력(퓨샷) 비용 | 데이터 · GPU 초기 비용 · 이후 짧은 입력 |
| 데이터 (p.8) | 0 ~ 수십 개 예시 | **최소 100개 ~ 수만 개** |
| 한계 | 컨텍스트 창 · Lost in the Middle | 파괴적 망각 · 데이터 품질 |

![프롬프트 vs 파인튜닝 토큰 애니메이션](./lecture/images/anim_01_prompt_vs_finetune_tokens.gif)

🎬 Qwen 토크나이저로 센 한 번 호출의 입력 토큰 : 시스템 + 예시 2개(퓨샷) 316 · 시스템 + 질문 102 · 질문만 66(79% 감소 — 교재의 '80% 이상' 과 비슷). 오른쪽처럼 누적 토큰은 호출 수에 **직선으로** 는다(기하급수가 아니다).

---

## 2. 전체 파인튜닝 · PEFT · LoRA · QLoRA (교재 p.9~12 · `LoRA 개념.pdf`)

### PEFT — 원본은 얼리고 아주 일부만 학습 (p.10~11)

**PEFT**(Parameter-Efficient Fine-Tuning)는 전체 파인튜닝의 **메모리 · 비용**과 **망각** 문제를 피하려고, 사전 학습된 가중치는 그대로 두고 아주 적은 수의 파라미터만 학습하는 방법들의 묶음이다. LoRA 는 그중 가장 많이 쓰이는 한 갈래다.

| 갈래 | 무엇을 학습하나 | 대표 방법 |
|---|---|---|
| 추가형 (Additive) | 원본 사이 · 앞에 새 작은 부품을 끼워 그것만 | Adapter · Prefix Tuning · Prompt Tuning · (IA)³ |
| 선택형 (Selective) | 원본 파라미터 중 일부만 골라 | BitFit (bias 만) · 마지막 몇 층만 |
| 재매개변수화 (Reparameterization) | 변화량 `ΔW` 를 작은 행렬 곱 `BA` 로 | **LoRA** · AdaLoRA · DoRA |
| 양자화 + PEFT | 원본은 4비트로 얼리고 LoRA | **QLoRA** |

![PEFT 방법 비교 애니메이션](./lecture/images/anim_07_peft_methods.gif)

🎬 `peft` 라이브러리로 실제 Qwen2.5-0.5B(4억 9,403만 개)에 여러 PEFT 방법을 붙여 센 학습 대상 수 (로그 눈금). LoRA r=8 은 모든 선형층에 붙이면 440만 개(0.89%) · q·v 에만 붙이면 54만 개(0.11%), (IA)³ · Prefix Tuning 12만 개(0.025%), BitFit 2만 7,648개, Prompt Tuning 1만 7,920개. LoRA · (IA)³ · BitFit 은 붙인 직후 출력이 원본과 **똑같고**, Prefix · Prompt Tuning 은 가상 토큰 때문에 바로 달라진다. LoRA 어댑터 파일은 17.6MB — 원본(약 988MB) 하나에 업무별 어댑터를 바꿔 끼울 수 있다.

### LoRA · QLoRA

$$h = W x + B A x, \qquad W\ (d \times k)\ \text{고정}, \quad B\ (d \times r) \cdot A\ (r \times k)\ \text{학습}, \quad r \ll d$$

![LoRA 저랭크 애니메이션](./lecture/images/anim_02_lora_low_rank.gif)

🎬 4000×4000 행렬(1,600만 개)은 잠가 두고 A(r×4000) · B(4000×r)만 학습한다. r 이 1 → 64 로 커지면 학습 대상이 0.05% → 3.2% 로 늘고, r = 8 에서 `LoRA 개념.pdf` 의 64,000개 = 0.4% 가 된다.

| 확인 (직접 만든 `LoRALinear`) | 결과 |
|---|---|
| 학습 대상 | 64,000 / 16,000,000 = 0.40% |
| `B = 0` 으로 시작 | 처음 출력이 원본과 **완전히 같음** |
| 5번 학습 후 | 원본 `W` 그대로 · `ΔW = BA` 의 rank = 8 |
| 학습 후 `W + BA` 로 합치기 | 한 행렬의 출력이 LoRA 층과 같음 → 추론은 원본과 같은 크기 · 속도 (`merge_and_unload()`) |
| QLoRA 4비트의 실제 크기 | 64개 묶음마다 스케일 → 파라미터당 4.5비트 (이중 양자화 4.127비트) = 16비트의 26~28% |

![메모리 · 계산 애니메이션](./lecture/images/anim_03_memory_budget.gif)

🎬 왼쪽 : 파라미터당 바이트로 어림한 학습 메모리 — 8B 전체 파인튜닝은 약 128GB(교재 '100GB 이상' 과 맞음), LoRA 16GB, QLoRA 약 4GB(묶음 스케일까지 넣으면 4.1~4.5GB). 오른쪽 : 4000×4000 층 3개로 잰 LoRA / 전체 비율 — 학습 대상 · 기울기+Adam 메모리는 0.4% 지만 **한 단계 계산 시간은 64%**(이번 측정 36% 감소 · 실행마다 23~36% · 이론값 38%)다. 고정된 W 를 지나는 순전파 · 입력 기울기 계산은 그대로 남기 때문이다.

---

## 3. 실습1 — Qwen2.5-0.5B 전체 파인튜닝 (필기 `파인튜닝_실습1`)

```python
training_args = SFTConfig(num_train_epochs=10, per_device_train_batch_size=1, gradient_accumulation_steps=2,
                          learning_rate=5e-5, fp16=True, packing=False, max_length=512, ...)
trainer = SFTTrainer(model=model, train_dataset=hf_dataset, args=training_args, processing_class=tokenizer)
trainer.train()          # 데이터 2건 → 단계당 2건 → 10번 업데이트
```

| 수업 (T4 GPU) | 결과 · 🧪 확인 |
|---|---|
| 학습 전 | 길게 말하고 태그 없음 · 150토큰에서 끊김 |
| 생성 방식 | Qwen2.5 기본 설정이 `do_sample=True` → 수업 코드는 **온도 0.1 샘플링** (같은 호출을 시드 4개로 돌리니 답이 모두 다름 · greedy 는 수업 출력과 앞 173자까지 같음) |
| 손실 | 1~3단계 `3.236641` 같은 값 → 10단계 0.0098 · **fp16 손실 배율이 넘쳐 업데이트 3번 건너뜀** (fp32 첫 단계 기울기 최댓값 5.94 × 65536 · 32768 · 16384 > 65504, × 8192 에서 통과 — 예측이 표와 일치) |
| 학습 후 | '절대 불가합니다. 외부망에서의 우회 접속 통로는 … VPN … [SKN-AI-CENTER]' |

![전체 파인튜닝 암기 애니메이션](./lecture/images/anim_04_full_ft_memorization.gif)

🎬 왼쪽 : 수업(fp16)과 CPU 재현(fp32)의 손실. 둘 다 0 근처까지 내려간다. 오른쪽 : CPU 재현 모델의 학습 후 답변. 수업 평가 질문에는 **학습 답변 문장을 100% 그대로**(소스코드 질문에 VPN 이야기), 허용될 만한 질문(팀 메신저로 회의록)에는 **'비인가 원격 제어 프로그램을 설치해서 집에서 접속해도 됩니다'**, 시스템 프롬프트 없는 파이썬 질문에는 틀린 설명을 했다.

---

## 4. 🧪 답변에만 손실 · 같은 데이터로 LoRA

![전체 vs LoRA 애니메이션](./lecture/images/anim_05_full_vs_lora.gif)

🎬 질문 5개에 대한 학습 전 / 전체 파인튜닝(수업 방식) / 전체 파인튜닝(답변 토큰에만 손실) / LoRA(r=8, q·k·v·o·gate·up·down) 답변. 수업 방식은 학습 **질문** 문장까지 이어 써 '설치해도 됩니다' 가 나왔고(빨강), 답변에만 손실을 걸자 그 현상은 사라졌지만 회의록 질문도 '절대 불가합니다' 틀로 거절하고 파이썬 질문에는 '리스트를 정렬하십시오. [SKQ]' 로 더 망가졌다. LoRA 는 보안 질문에 짧은 답 + 태그 형식만 배우고 일반 상식 · 파이썬 답은 원래 모델대로였다.

| | 전체 (수업 방식) | 전체 (답변만 손실) | LoRA r=8 |
|---|---|---|---|
| 손실에 넣은 토큰 | 166 / 166 (질문 포함) | 72 / 166 (답변만) | 166 / 166 |
| 학습 대상 | 3억 5,790만 개 (72%, 임베딩 고정) | 같음 | 440만 개 (0.89%) |
| 최종 손실 | 0.04 | 0.02 | 1.39 |
| 허용될 만한 질문 | 학습 질문 문장 + '됩니다' (위험) | 답변 틀로 거절 (과잉 거절) | '안 됩니다' (과잉 거절) |
| 일반 능력 (파이썬) | 틀린 설명 | 더 망가짐 | 유지 |
| 최대 메모리 | 6.1GB (AdamW 는 초과로 종료 → Adafactor) | 6.1GB | 4.5GB (AdamW) |

- 세 방법 모두 **데이터 2건으로는 보안 규정을 배우지 못했다** — 손실 범위나 방법보다 데이터의 양 · 다양성(허용 예시 포함)이 먼저다

---

## 5. MCP 멀티 서버 + LangGraph 오케스트레이터 (Agent 교재 p.174~177)

![멀티 서버 흐름 애니메이션](./lecture/images/anim_06_multiserver_flow.gif)

🎬 `MCPAdapter` 하나로 서버 프로세스 2개를 띄우고 `supervisor → research → supervisor → report → END` 로 실행. 필기처럼 `research_raw` 를 비우지 않으면 2턴째(배터리 재활용) supervisor 가 1턴(전기차)의 조사 자료를 보고 **조사를 건너뛰어** 엉뚱한 자료로 보고서를 쓴다. 턴마다 비우면 다시 조사한다.

| 확인 | 결과 |
|---|---|
| 도구 이름 | 서버 1개 → `conduct_market_research` · 2개 → `MarketResearchExpert_conduct_market_research` — 필기 `get_tool` 설명이 맞다 |
| 서버 이름에 공백 · 하이픈 | 도구 이름에 그대로 (`report writer_write_final_report`) — 공백은 OpenAI · Anthropic 도구 이름 규칙(영문 · 숫자 · `_` · `-`, 64자 이하) 위반 → 공백 없이 |
| `partial(research_node, tool_map=tool_map)` | 노드는 `state` 만 받으므로 `tool_map` 을 미리 채워 등록 |
| 2턴 (필기 방식) | 경로 `supervisor → report` · 조사 주제가 1턴 질문 |
| 2턴 (턴마다 `research_raw=''`) | 경로 `supervisor → research → supervisor → report` |

---

## 정리

| 주제 | 핵심 |
|---|---|
| 프롬프트 vs 파인튜닝 | 입력을 바꿀까 · 가중치를 바꿀까 — 비용은 호출 수에 비례 |
| 전체 파인튜닝 | 파라미터당 약 16바이트 · 데이터가 적으면 **외우고 망가진다** |
| PEFT | 원본은 얼리고 1% 미만만 학습 — 추가형 · 선택형 · 재매개변수화(LoRA) · 양자화(QLoRA) · 어댑터 파일만 따로 저장 |
| LoRA | `h = Wx + BAx` · 학습 대상 · 옵티마이저 메모리 0.4% · 계산 시간은 1/4~1/3 감소 · 학습 후 `W + BA` 로 합칠 수 있음 |
| QLoRA | 원본 4비트(스케일 포함 약 4.1~4.5비트) + LoRA |
| SFT 손실 | 기본값은 질문 토큰까지 학습 → 답변에만 걸면 질문 이어 쓰기는 사라짐 · 암기는 데이터 문제 |
| 생성 | Qwen2.5 기본은 샘플링 — 비교 · 평가는 `do_sample=False` |
| MCP 멀티 서버 | 서버 2개 이상이면 `서버_도구` · 리듀서 없는 상태는 턴마다 비우기 |

---

## 🔁 복습

**필기 · 교재에서 고친 부분**
- [x] 필기 결론 '보안 기준을 정확하게 준수' → CPU 재현으로 확인하니 **학습 문장 2개 암기** · 허용 질문에 '설치해도 됩니다' · 일반 능력 손상
- [x] 필기 수업 손실 1~3단계 같은 값 → fp16 손실 배율이 넘쳐 업데이트 3번 건너뜀 (실제 학습은 7단계) — fp32 기울기 최댓값 5.94 로 계산한 예측과 일치
- [x] 필기 `temperature=0.1` · '무작위성 배제' → Qwen2.5 기본 설정이 `do_sample=True` 라 **온도 0.1 샘플링** (무작위성을 줄일 뿐 · 시드마다 답이 다름) → 비교 · 평가는 `do_sample=False`
- [x] 필기 'Qwen 은 pad_token 이 비어 있어 eos 로 대신' → Qwen2.5 는 pad(`<|endoftext|>`)가 이미 있고 eos(`<|im_end|>`)와 다름 → 바꿀 필요 없음 (이번 실습은 배치 1개라 영향 없음)
- [x] 필기 주석 `fp16=True` = '기울기 계산을 16비트로' → 혼합 정밀도 : 원본 가중치 · 업데이트는 32비트, 손실 배율로 넘침 관리
- [x] 필기 `decode(output_ids[0])` 가 프롬프트까지 출력 → 새 토큰만 잘라 디코딩
- [x] 필기 주석 `model.eval()` = '가중치 잠금' → 추론 모드 전환 (기울기는 `torch.no_grad()`) · `device_map="Auto"` → `"auto"` · generate '학습에 필요한' → 추론에 필요한
- [x] 필기 SFT 기본값 → system · user 토큰까지 손실 계산(마스킹 0 / 166) → 답변에만 걸어 보니(마스킹 94 / 166) 질문 문장을 이어 쓰는 현상은 사라졌지만 암기 · 과잉 거절은 그대로
- [x] 교재 p.7 비용이 '기하급수적으로' → 호출 수에 비례(선형)
- [x] 교재 p.9 망각을 막으려 '가중치 감쇠를 강하게' → 감쇠는 0 쪽으로 당기는 규제라 원래 가중치를 지키지 않음 — 원래 가중치 쪽 규제(L2-SP · EWC) · 일반 데이터 섞기 · 짧은 학습 · PEFT
- [x] 교재 p.10 '연산량 99.6% 절감' → 99.6% 는 학습 대상 · 기울기 · 옵티마이저 메모리. 계산 시간은 이론 38% · 실측 23~36% 감소
- [x] 교재 p.10 PEFT 는 원본을 '단 1비트도 건드리지 않는다' → LoRA · (IA)³ · Prefix · Prompt Tuning 은 맞지만 BitFit 처럼 원본 bias 를 직접 학습하는 PEFT 도 있음 (Qwen2.5-0.5B 에서 2만 7,648개)
- [x] 교재 p.11 'PEFT 의 대표적 아키텍처 = 로우랭크 재매개변수화' → 가장 널리 쓰는 한 갈래 · PEFT 에는 추가형 · 선택형도 있음
- [x] 교재 p.12 16비트 = '소수점 아래 3~4자리' → 유효숫자 약 3자리 (`1234.5678` → `1235`)
- [x] 교재 p.12 4비트로 '용량 1/4' → 대략 맞음 · 묶음 스케일 때문에 파라미터당 4.13~4.5비트 (16비트의 26~28%)
- [x] `LoRA 개념.pdf` A(4000×8) · B(8×4000) · `ABX` → 논문 · peft 표기는 `ΔW = BA` (A = r×입력, B = 출력×r)
- [x] 필기 `multiserver_client.py` 진행 중 → supervisor(PydanticAI 구조화) · research · report · 라우팅 · 체크포인터까지 완성
- [x] 필기 `research_raw` 리듀서 없음 → 2턴째 조사 건너뜀 → 턴마다 비우기
- [x] 필기 주석 `tool_map = {}` '빈 리스트' → 빈 딕셔너리 · `main()` docstring 의 `tool_server_architecture.py` → 서버 2개 · `print(tool_map)` → 이름만
- [x] Agent 교재 p.175 `onduct_market_research` → `conduct_market_research`

**직접 해본 것**
- Qwen 토크나이저로 퓨샷 / 질문만 입력 토큰 세기
- `peft` 로 Qwen2.5-0.5B 에 LoRA · (IA)³ · Prefix · Prompt Tuning 을 붙이고 BitFit 과 함께 학습 대상 수 · 붙인 직후 출력 · 어댑터 파일 크기 비교
- `LoRALinear` 를 직접 만들어 파라미터 수 · `B=0` 초기화 · 원본 고정 · `W + BA` 합치기 확인, 4000×4000 층 3개로 시간 실측
- 8GB CPU 에서 전체 파인튜닝 재현 (AdamW 메모리 초과 → Adafactor · 임베딩 고정 · gradient checkpointing)
- 학습에 없던 질문 · 허용될 만한 질문 · 일반 질문으로 학습 전후 비교, 답변에만 손실을 건 전체 파인튜닝 · LoRA 비교
- 수업 생성 코드를 시드 4개로 반복 (샘플링 확인) · fp32 첫 단계 기울기로 fp16 업데이트 건너뛰기 횟수 예측
- MCP 서버 2개(진짜 · 모의) · 도구 이름 접두사 확인 · 오케스트레이터 완성 · 2턴 실행
- `FuncAnimation` 으로 토큰 비용 · LoRA 저랭크 · 메모리 · 암기 · 전체 vs LoRA · 멀티 서버 흐름 · PEFT 방법 비교 애니메이션

**막혔던 부분 / 질문**
- [ ] 보안 데이터를 100개 이상(허용 / 거절 섞기)으로 늘리고, 학습에 없는 질문으로 평가 — 교재 p.16~ 의 BLEU · ROUGE · BERTScore · LLM-as-a-Judge 로 점수 매기기
- [ ] Qwen2.5 채팅 템플릿에서 `assistant_only_loss=True` 를 쓰려면? (템플릿에 생성 구간 표시 필요) — 아니면 prompt-completion 형식
- [ ] QLoRA 를 Colab T4 에서 `bitsandbytes` 4비트로 실제 실행해 메모리 비교
- [ ] MCP 2턴째 '그럼 국내 배터리 재활용 시장은?' 처럼 대명사가 있는 질문은 검색 전에 대화 기록으로 재구성하기 (Day 055 의 rephrase)
- [ ] 다음 시간 : sLLM 의 대두 배경 · 대표 sLLM (파인튜닝 교재 p.13~)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

---

## 🔗 참고 링크

- [LoRA: Low-Rank Adaptation of Large Language Models (Hu et al., 2021)](https://arxiv.org/abs/2106.09685) · [QLoRA (Dettmers et al., 2023)](https://arxiv.org/abs/2305.14314)
- [TRL SFTTrainer](https://huggingface.co/docs/trl/sft_trainer) · [PEFT 라이브러리](https://huggingface.co/docs/peft) · [PEFT LoRA](https://huggingface.co/docs/peft/package_reference/lora)
- [Scaling Down to Scale Up: A Guide to Parameter-Efficient Fine-Tuning (Lialin et al., 2023)](https://arxiv.org/abs/2303.15647) — PEFT 갈래 정리
- [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
- [Transformers 혼합 정밀도 학습](https://huggingface.co/docs/transformers/perf_train_gpu_one)
- [Model Context Protocol](https://modelcontextprotocol.io/specification) · [LangChain MCP](https://docs.langchain.com/oss/python/langchain/mcp)
- 이전 : [Day 058 — MCP 3계층 · JSON-RPC · 단일 서버-클라이언트](../2026-11-30/README.md)
