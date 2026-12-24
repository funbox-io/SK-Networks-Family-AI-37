# 2026-12-24 수업 실습 — 서울시 상권 분석 에이전트 완성본 : LangGraph 그래프 · PydanticAI 구조화 출력 · MySQL 체크포인터

| 파일 | 내용 |
|---|---|
| [`data_analysis_agent_완성본.ipynb`](./data_analysis_agent_완성본.ipynb) | 수업 노트북 원본 — 상권 분석 에이전트 완성본 (자료형 3개 · 상태 · 도구 함수 2개 · PydanticAI 에이전트 3개 · 노드 5개 · 조건부 그래프 · `main()`). **📝 MySQL 비밀번호 자리 4곳만 `****` 로 가렸다** (코드 1 · 출력의 접속 주소 1 · 같은 값인 사원 번호 2) |
| [`seoul_commercial_agent.ipynb`](./seoul_commercial_agent.ipynb) | 정리본 — 환경 설정(비밀번호 · 키는 `.env`) → 구조화된 출력 · `add_messages` → 도구 함수(연결 닫기) · **PyMySQL 호환 패치가 필요한 이유** → 에이전트 · 노드 · 그래프 → **🧪 가상 데이터 · 가짜 모델로 2턴 실행 · 체크포인터 기억 확인 · 패치 없이 `TypeError`** → **연도 비교 함정(분기 수)** → 📼 수업 출력 읽기 → **🧪 SQL 안전장치(검사 · 읽기 전용 계정)** |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값은 정리본의 실제 실행 결과 (🧪 가상 데이터) |

**앞 이야기** — 같은 에이전트는 [Day 057 (11-27)](../../2026-11-27/README.md) 에 수업 필기(노드 함수는 주석에서 멈춤) · CSV → MySQL 파이프라인으로 처음 다뤘다. 오늘 받은 것은 노드 · 그래프 · 실행 함수까지 채운 **완성본**이고, `MODEL_NAME` 이 `openai:gpt-5-nano` → **`openai:gpt-6-luna`** 로 바뀌었다.

**올리지 않은 것** — `.env` · 수업 MySQL 의 `seoul_commercial` 데이터(서울시 상권분석서비스 추정매출 — 받지 못함) · 교재 PDF. 🧪 칸은 그 대신 같은 55개 컬럼의 **가상 데이터 74행**을 별도 DB `langgraph_demo` 에 만들어 쓰고 마지막에 지운다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 🧪 | 작업 공간 재현 — LLM 자리에 PydanticAI **`FunctionModel`**(정해 둔 규칙으로 답하는 가짜 모델) · LangChain 가짜 채팅 모델, MySQL 은 **MariaDB 10.11**, 데이터는 **가상**(상권 이름이 `가상골목 가` 처럼 시작). 그래프 · 상태 · DB · 체크포인터는 진짜로 돈다 |
| 📼 | 수업에서 실제 OpenAI 모델 · 서울시 데이터로 실행한 출력을 옮김 (`await main()` 셀 — `input()` 대화형이라 실행하지 않음) |
| `****` | 비밀번호 · 같은 값의 사원 번호를 가린 자리 |
| `📝` | 수업 코드 · 출력에서 고칠 점 · 보충 |

정리본은 실제로 끝까지 실행 · 파이썬 오류 0 (📼 셀 1개만 실행하지 않음) — `TypeError` · `1146` · `1142` 는 일부러 낸 결과다. 비밀번호 · API 키는 값을 찍지 않았다.

## 실행 방법
1. 설치 : `pip install "pydantic-ai-slim[openai]" langgraph langchain-openai langgraph-checkpoint-mysql aiomysql pymysql python-dotenv sqlglot`
2. MySQL(또는 MariaDB) 실행 · `.env` 에 `MYSQL_PASSWORD` (필요하면 `MYSQL_HOST` · `MYSQL_PORT` · `MYSQL_USER` · `MYSQL_DB`), 실제 모델로 돌릴 때는 `OPENAI_API_KEY`
3. 정리본을 위에서부터 실행 — 🧪 칸은 OpenAI 키 없이 돈다 (약 20초). 수업 DB 로 대화형 실행은 `MYSQL_DB = 'langgraph_db'` 상태에서 `await main()`
4. 정리 환경 : Python 3.13 · pydantic-ai-slim 2.84.0 · langgraph 1.3.6 · langgraph-checkpoint-mysql 3.0.0 · langchain-openai 1.8.11 · aiomysql 0.3.2 · PyMySQL 1.2.4 · sqlglot 30.41 · MariaDB 10.11

## 교재 범위
| 교재 | 쪽 | 오늘 노트 |
|---|---|---|
| `AI Agent` 교재 | 25-2 서울시 상권 분석 멀티 에이전트 — 개발 시나리오 2단계 핵심 로직 (**p.148~149**, Day 057 에서 다룬 쪽)의 완성 코드. 오늘은 교재 PDF 를 받지 않아 새로 나간 쪽이 있는지는 확인하지 못했다 | 정리본 전체 |

## 결과 요약
| 실습 | 결과 |
|---|---|
| 모델 이름 | `openai:gpt-6-luna` — pydantic-ai 2.84 의 모델 이름 목록에 있음 · 일반 답변 노드의 `gpt-5-nano` 는 **2026-12-11 지원 종료**(OpenAI 목록 · 대체 `gpt-6-luna`) |
| 그래프 | 노드 5개 + 조건부 엣지 `chat_path` / `data_path` (`draw_mermaid` 출력) |
| PyMySQL 호환 | `escape_bytes_prefixed = 'DO NOT IMPORT THIS!!!'` (문자열) → 패치 없이 체크포인터 저장 시 **`TypeError: 'str' object is not callable`** · 패치 후 `X'…'` |
| 🧪 2턴 실행 | '안녕!' → `chat_path` · 매출 질문 → `data_path`(SQL → 실행 → 보고서) · 두 번째 질문에서 **이전 대화 2줄**을 받음 |
| 🧪 체크포인터 | `session_demo` 메시지 **4개** · 체크포인트 10개 · `session_other` 0개 |
| 🧪 연도 비교 함정 | 수업 SQL 1위 `가상골목 라`(2024년 자료 **1개 분기**) 756,645,457 → 분기 수를 맞춘 SQL 1위 `가상골목 가` 219,688,477 |
| 📼 수업 출력 | 노드 이름 · 표 이름 `seoul_trdar_selng` 이 완성본 코드와 다름(이전 버전 출력) · 1위 신우어린이공원 2024 → 2025 **약 48배** · 요약의 연도 표현이 거꾸로 · 제목 두 번 |
| 🧪 SQL 안전장치 | 수업 방식 : `DELETE` 는 commit 이 없어 되돌려짐 · **`DROP TABLE` 은 바로 확정**(`1146 … doesn't exist`) / `sqlglot` 검사 : SELECT 1개만 통과 / 읽기 전용 계정 : `1142 … command denied` |
