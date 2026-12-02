# 2026-12-01 수업 실습 — 파인튜닝 1일차(전체 파인튜닝 · LoRA 개념) · MCP 2일차(멀티 서버 + LangGraph 오케스트레이터)

| 파일 | 내용 |
|---|---|
| `파인튜닝_실습1.ipynb` | 수업 필기 원본 — Qwen2.5-0.5B-Instruct 를 사내 보안 답변 2건으로 **전체 파인튜닝** (Colab T4 GPU 실행본) |
| [`full_finetuning_security_guard.ipynb`](./full_finetuning_security_guard.ipynb) | 파인튜닝 교재 p.1~12 정리 · 실행본 — 프롬프트 vs 파인튜닝(실제 토큰 수) → 전체 파인튜닝 메모리 → **PEFT 갈래 · `peft` 로 여러 방법 붙여 비교** → LoRA 를 직접 만들어 보기 · '연산량 99.6%' 실측 → QLoRA · 16비트 정밀도 → 실습1 (📼 수업 출력 · 🧪 생성 방식 · fp16 건너뛰기 확인) → **🧪 CPU 재현 + 다른 질문 5개로 확인** → 🧪 답변에만 손실 → 🧪 같은 데이터로 LoRA 비교 |
| [`finetune_cpu_repro.py`](./finetune_cpu_repro.py) | 🧪 GPU 없이 같은 학습을 돌리는 스크립트 — `python finetune_cpu_repro.py full` / `lora` |
| `finetune_full_results.json` · `finetune_lora_results.json` · `finetune_full_completion_results.json` | 위 스크립트의 실제 실행 결과 (학습 전후 답변 · 손실 · 메모리) — 마지막은 답변 토큰에만 손실을 건 전체 파인튜닝 |
| [`verify_class_claims.py`](./verify_class_claims.py) · `class_claims_check.json` | 🧪 수업 출력의 두 현상 확인 — 생성이 샘플링인지(시드 4개) · 손실 1~3단계가 같은 이유(fp16 손실 배율) |
| `multiserver_client.py` | 수업 필기 원본 — 멀티 서버 클라이언트 (supervisor 노드를 쓰다 멈춤) |
| [`mcp_multiserver_orchestrator.ipynb`](./mcp_multiserver_orchestrator.ipynb) | Agent 교재 p.174~177 — 서버 2개 만들기 → 도구 이름 접두사 확인 · `get_tool` → 클라이언트 완성(supervisor · research · report · 라우팅 · 체크포인터) → 🧪 2턴 실행 · 조사 자료가 남는 문제 → 완성 파일 실행 |
| `market_research_server.py` · `report_writing_server.py` | ⏳ 교재 설명대로 만든 진짜 서버 (Tavily · OpenAI) |
| `fake_market_research_server.py` · `fake_report_writing_server.py` | 🧪 키 없이 돌리는 같은 이름 · 같은 스키마의 모의 서버 |
| [`multiserver_client_completed.py`](./multiserver_client_completed.py) | 완성한 클라이언트 — `python multiserver_client_completed.py "질문"` |
| `client_architecture.py` · `tool_server_architecture.py` | 수업 필기 원본 — [Day 058](../../2026-11-30/lecture/) 과 **같은 파일** |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 7개 (실제 실행 결과로 그림) |

교재 PDF · 수업 자료 `LoRA 개념.pdf` · `.env` · 체크포인트 DB(`*.sqlite`) · 학습한 모델 가중치는 올리지 않았다 (`LoRA 개념.pdf` 의 내용은 노트 §2-2 와 `anim_02` 로 다시 그렸다).

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `# 📼` | **수업 시간(Colab T4 GPU)에 실제로 실행한 결과**를 필기 원본에서 옮긴 출력 |
| `# ⏳` | GPU 또는 API 키가 필요해 **출력이 비어 있는 셀** — 직접 실행 |
| `# 🧪` | 파인튜닝 : 정리 환경(CPU · 메모리 8GB)에서 **같은 학습을 실제로 다시 돌린 결과** (fp32 · Adafactor · 임베딩 고정) / MCP : **모의 서버 · 규칙 supervisor**(PydanticAI `FunctionModel`)로 실제 실행 — 서버 프로세스 · 그래프 · 체크포인트는 진짜와 같다 |
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 |

## 실행 방법
1. **파인튜닝 (수업)** : Colab T4 GPU → `!pip install datasets trl accelerate python-dotenv openai` → `파인튜닝_실습1.ipynb`
2. **파인튜닝 (CPU 재현)** : `pip install torch transformers trl peft datasets accelerate` → `python finetune_cpu_repro.py full` (약 5분 · 메모리 약 6GB) · `lora` (약 3분 · 4.5GB) · `full_completion` (약 5분) · `python verify_class_claims.py` (약 3분)
3. **MCP 멀티 서버** : `pip install "mcp>=2.0.0" "langchain[mcp]>=1.4.0" langgraph langgraph-checkpoint-sqlite aiosqlite "pydantic-ai-slim[openai]" langchain-tavily langchain-openai python-dotenv` → `.env`(`OPENAI_API_KEY` · `TAVILY_API_KEY`) → `python multiserver_client_completed.py` (키가 없으면 모의 서버로 실행)
4. 정리 환경 : CPU 2코어 · 메모리 8GB · `torch 2.15` · `transformers 5.23` · `trl 1.19` · `peft 0.22` · `mcp 2.3.0` · `langchain 1.5.0` · `langgraph 1.2.21` · `pydantic-ai-slim 2.76.0`

## 결과 요약
| 실습 | 결과 |
|---|---|
| 입력 토큰 (Qwen 토크나이저) | 퓨샷(시스템 + 예시 2개) 316 → 질문만 66 (79% 감소) — 호출 수에 **비례** |
| LoRA 4000×4000, r=8 | 64,000개 = 0.40% · `B=0` 시작이라 처음 출력은 원본과 같음 · 학습 후 원본 `W` 그대로 |
| PEFT 방법별 학습 대상 (`peft` · Qwen2.5-0.5B) | LoRA r=8 모든 선형층 4,399,104 (0.89%) · q·v 만 540,672 (0.11%) · (IA)³ 122,880 · Prefix 122,880 · BitFit 27,648 · Prompt 17,920 — LoRA · (IA)³ · BitFit 은 붙인 직후 출력 = 원본 · LoRA 어댑터 파일 17.6MB |
| '연산량 99.6%' 실측 (층 3개) | 학습 대상 · 기울기+Adam 메모리 **99.6% 감소** · 한 단계 계산 시간은 **36% 감소** (이론 38% · 실행마다 23~36%) |
| QLoRA 실제 비트 | 파라미터당 4.5비트 (이중 양자화 4.127비트) = 16비트의 26~28% |
| 수업 생성 방식 | Qwen2.5 기본 `do_sample=True` → 온도 0.1 샘플링 · 시드 4개 답이 모두 다름 · greedy 는 수업 출력과 앞 173자 같음 |
| 수업 손실 | 1~3단계 3.236641 같은 값 → 10단계 0.0098 · fp32 첫 단계 기울기 최댓값 5.94 → 배율 65536 · 32768 · 16384 에서 fp16 넘침 = **3번 건너뜀 예측이 표와 일치** |
| Qwen2.5 pad / eos | pad 토큰 endoftext(151643) · eos 토큰 im_end(151645) — 처음부터 다름 |
| CPU 재현 (전체) | AdamW 는 메모리 초과로 종료 → Adafactor · 임베딩 고정으로 손실 3.23 → 0.04 · 수업과 **같은 답변** 재현 |
| 학습 후 '허용될 만한 질문' | **'사내 PC에 비인가 원격 제어 프로그램을 설치해서 집에서 접속해도 됩니다 …'** — 학습 질문 문장을 이어 써 규정과 반대로 답함 |
| 답변 토큰에만 손실 (94 / 166 마스킹) | 질문 이어 쓰기는 사라짐 · 회의록 질문도 '절대 불가합니다' 틀로 거절 · 파이썬 질문 '리스트를 정렬하십시오. [SKQ]' |
| 학습 후 일반 질문 | 파이썬 정렬 : `sorted()` 예시(정답) → 'sort() 는 정렬된 상태로 원소들을 반환'(틀림) |
| LoRA r=8 (같은 데이터) | 학습 대상 440만 개(0.89%) · 손실 1.39 · 보안 질문에 형식(짧은 답 + 태그)만 배움 · 일반 능력 유지 · 메모리 4.5GB |
| MCP 도구 이름 | 서버 1개 `conduct_market_research` · 2개 `MarketResearchExpert_conduct_market_research` (필기 설명 맞음) · 서버 이름의 공백도 그대로 붙음 → 공백 없이 |
| MCP 2턴 (필기 방식) | 2턴째 supervisor → **report** — 1턴(전기차) 조사 자료로 배터리 재활용 보고서 |
| MCP 2턴 (턴마다 비우기) | supervisor → research → supervisor → report · 체크포인트 12개 |
