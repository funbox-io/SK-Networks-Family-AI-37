# 2026-12-03 수업 실습 — 파인튜닝 2일차 : sLLM 의 대두 · 대표 sLLM · QLoRA(4비트 + LoRA)로 Gemma 4 12B 사내 보안 답변 학습

| 파일 | 내용 |
|---|---|
| `파인튜닝_실습2.ipynb` | 수업 필기 원본 — Gemma 4 12B 를 4비트(NF4 · 이중 양자화)로 올리고 LoRA(r=16 · q·k·v·o)로 학습 (Colab T4 GPU 실행본) |
| `파인튜닝_실습1.ipynb` | 수업 필기 원본 — [Day 059](../../2026-12-01/lecture/) 에 올린 파일과 **코드 · 출력이 같다** (정리는 Day 059 노트) |
| [`qlora_gemma4_security_guard.ipynb`](./qlora_gemma4_security_guard.ipynb) | 교재 p.13~15 · 실습2 정리 · 실행본 — sLLM 배경 → **대표 sLLM 을 Hugging Face 실제 정보로 확인** → 한국어 토큰 수 비교 → QLoRA 구성 · Gemma 4 12B 메모리 계산 → 실습2 (📼 수업 출력) · Gemma 채팅 템플릿 · LoRA 학습 대상 수 직접 확인 → **수업 평가 코드 오류** → 🧪 같은 QLoRA 방법을 CPU 에서 재현 |
| [`qlora_cpu_repro.py`](./qlora_cpu_repro.py) | 🧪 같은 QLoRA 방법을 Qwen2.5-0.5B 에 적용하는 스크립트 — `python qlora_cpu_repro.py qlora` / `lora16` |
| `qlora_qlora_results.json` · `qlora_lora16_results.json` | 위 스크립트의 실제 실행 결과 (학습 전후 답변 5개 · 손실 · 메모리) |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 6개 (실제 정보 · 실행 결과로 그림) |

교재 PDF 는 올리지 않았다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `# 📼` | **수업 시간(Colab T4 GPU)에 실제로 실행한 결과**를 필기 원본에서 옮긴 출력 |
| `# 🧪` | Gemma 4 12B 는 CPU 8GB 에 올릴 수 없어, **같은 QLoRA 방법을 Qwen2.5-0.5B 에** 적용해 실제로 돌린 결과 |
| 표시 없음 | 정리 노트북에서 실제로 실행한 셀 — Gemma 4 12B 의 **설정 파일 · 토크나이저 · 가중치 없는(meta) 모델 구조**로 확인 |

## 실행 방법
1. **수업** : Colab T4 GPU → `!pip install datasets trl accelerate bitsandbytes peft` → `파인튜닝_실습2.ipynb`
2. **CPU 재현** : `pip install torch transformers trl peft datasets accelerate bitsandbytes` → `python qlora_cpu_repro.py qlora` · `lora16` (각 약 3분 · 최대 메모리 2.6GB / 5.2GB)
3. 정리 환경 : CPU 2코어 · 메모리 8GB · `torch 2.15` · `transformers 5.23` · `trl 1.19` · `peft 0.22` · `bitsandbytes 0.50.2`

## 결과 요약
| 실습 | 결과 |
|---|---|
| 대표 sLLM (교재 p.15) | Gemma 4 E2B · E4B · 12B · 26B-A4B(3.8B 활성) · 31B 모두 Apache 2.0 · **Phi-4-medium 은 없음**(phi-4 14.7B · Phi-4-mini 3.8B, MIT) · **35B MoE 는 Qwen3.5**(Qwen3 의 MoE 는 30B-A3B) |
| 한국어 토큰 수 (질문 · 답변 · 교재 문장 합) | Gemma 4 **133** · Qwen2.5 / Qwen3 177 · Qwen3.5 120 · Phi-4-mini 148 — 영어 문장은 모두 20 |
| Gemma 4 12B 메모리 (구조로 계산) | 16비트 23.9GB → 4비트 약 7.7GB (32%) — 임베딩 10억 개는 16비트로 남음 · T4 약 15GB |
| LoRA 학습 대상 (meta 모델로 확인) | **21,331,968 / 11,981,062,144 = 0.178%** — 수업 출력과 같음 · 184개 층 (전체 어텐션 8층은 v_proj 없음) |
| 수업 손실 | 5.67 → 1.74 (10단계) |
| 수업 '학습 후' 출력 | **학습 전 출력과 글자까지 같음** — 마지막 셀이 `output_tokens` 대신 학습 전 변수 `output_ids` 를 디코딩 · 새 질문(개인 이메일)이 출력에 없음 |
| Gemma 4 설정 | pad `<pad>`(0) 이미 있음 · 턴 끝 토큰 106번(turn) · 기본 `do_sample=True` · 추론 프롬프트에만 빈 생각 칸 |
| 🧪 QLoRA vs LoRA (Qwen2.5-0.5B) | 모델 451MB vs 1,976MB · 학습 중 최대 2.6GB vs 5.2GB · 손실 3.40 → 2.22 vs 3.23 → 2.13 · 4비트는 학습 전 답부터 달라짐 |
| 🧪 학습 후 답 | QLoRA 는 태그를 아직 못 배움 · 32비트 LoRA 는 태그는 붙였지만 '네, 가능합니다. 개인 이메일로 … 보내주시면' — **형식만 배우고 내용은 못 고침** |
