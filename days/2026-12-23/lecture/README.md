# 2026-12-23 수업 실습 — Django 5일차 : 작성자 `author = ForeignKey(User)` · 마이그레이션 `0005` / `0006` · `on_delete` + 서울시 상권 분석 에이전트 완성본

| 파일 | 내용 |
|---|---|
| [`work5/`](./work5/) | 수업 Django 프로젝트 원본 — [Day 074](../../2026-12-22/lecture/work5/) 에 이어서 **`author` ForeignKey** · 마이그레이션 **`0005_post_author`** · **`0006_alter_post_author`** · 목록 템플릿의 `p.author` 수정 (39개 파일) |
| `work5/django_project/settings.py` | 📝 `SECRET_KEY` 값만 `'django-insecure-****'` 로 가렸다 (나머지는 받은 그대로) |
| `work5/blog/templates/blog/ori/post_list.html` | 어제 폴더에는 없던 파일 — [Day 073](../../2026-12-21/lecture/work5/blog/templates/blog/ori/post_list.html) 의 것과 같은 파일이 다시 들어 있다 |
| [`django_author_foreignkey.ipynb`](./django_author_foreignkey.ipynb) | 지난 시간과 달라진 파일 → **`sqlmigrate 0005` · `0006`** · 1번 사용자가 없으면 `IntegrityError` → **`CASCADE` vs `SET_NULL`**(사용자를 지우면 글은?) · `fields.E320` → 작성자 없는 글이 **`NONE`** 으로 보임 → 관리자에서 작성자가 필수인 이유(`blank`) · 비밀번호 검증기 → **N + 1 쿼리 · `select_related`** → 수업 테스트 |
| [`data_analysis_agent_완성본.ipynb`](./data_analysis_agent_완성본.ipynb) | 수업 노트북 원본 — 서울시 상권 분석 에이전트 완성본 (자료형 3개 · 상태 · 도구 함수 2개 · PydanticAI 에이전트 3개 · 노드 5개 · 조건부 그래프 · `main()`). **📝 MySQL 비밀번호 자리 4곳만 `****` 로 가렸다** (코드 1 · 출력의 접속 주소 1 · 같은 값인 사원 번호 2) |
| [`seoul_commercial_agent.ipynb`](./seoul_commercial_agent.ipynb) | 에이전트 정리본 — 환경 설정(비밀번호 · 키는 `.env`) → 구조화된 출력 · `add_messages` → 도구 함수(연결 닫기) · **PyMySQL 호환 패치가 필요한 이유** → 에이전트 · 노드 · 그래프 → **🧪 가상 데이터 · 가짜 모델로 2턴 실행 · 체크포인터 기억 확인 · 패치 없이 `TypeError`** → **연도 비교 함정(분기 수)** → 📼 수업 출력 읽기 → **🧪 SQL 안전장치(검사 · 읽기 전용 계정)** |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 10개 — `anim_01~05` Django · `anim_06~10` 에이전트. 모든 값 · 화면은 실제 실행 결과 (Django 5.2.20 · Chromium · 에이전트는 🧪 가상 데이터) |

**받은 자료** — `work5-20261224T121129Z-1-001\work5` (12-24 에 내려받은 폴더)와 `data_analysis_agent_완성본.ipynb`. 마이그레이션 파일 · 수업 DB 기록으로 보면 `0005` 는 **12-23 09:38**, `0006` 은 **10:18** 에 만들어 적용했고, 그 뒤 작성자 없는 글 2개(5 · 6번)를 만들었다. 에이전트 완성본도 같은 12-23 자료로 함께 정리했다.

**에이전트 앞 이야기** — 같은 에이전트는 [Day 057 (11-27)](../../2026-11-27/README.md) 에 수업 필기(노드 함수는 주석에서 멈춤) · CSV → MySQL 파이프라인으로 처음 다뤘다. 이번 것은 노드 · 그래프 · 실행 함수까지 채운 **완성본**이고, `MODEL_NAME` 이 `openai:gpt-5-nano` → **`openai:gpt-6-luna`** 로 바뀌었다.

**올리지 않은 것** — `db.sqlite3` (관리자 계정 · 수업 중 쓴 글 6개) · `_media/` (대표 이미지 · 첨부 파일) · `.vscode/` · `__pycache__/` · 구글 드라이브가 만든 `desktop.ini` · `.env` · 수업 MySQL 의 `seoul_commercial` 데이터(서울시 상권분석서비스 추정매출 — 받지 못함). 수업 파일은 `SECRET_KEY` 한 줄 말고는 받은 그대로(CRLF 포함)이고, 고칠 점은 노트북의 📝 에 적었다. 수업 관리자 계정 `james` 의 비밀번호는 저장소에 적지 않는다.

> 화면 캡처의 회색 '대체 이미지' — 수업 템플릿은 대표 이미지가 없는 글에 `picsum.photos` 의 **무작위 실제 사진**을 넣는다. 사람이 찍힌 사진이 나올 수 있어 노트북 · GIF 에서는 회색 이미지로 바꿔 찍었다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ python manage.py …` · `--- 제목 ---` | 실행한 명령 · `shell -c` 코드와 그 출력 |
| `<가림>` · `<프로젝트 폴더>` · `<site-packages>/` · `****` | 비밀 키 · 내 컴퓨터 경로 · 비밀번호를 감춘 자리 |
| `← 종료 코드 1` | 일부러 낸 오류 (`IntegrityError` · `fields.E320`) |
| 🧪 | 에이전트 재현 — LLM 자리에 PydanticAI **`FunctionModel`**(정해 둔 규칙으로 답하는 가짜 모델) · LangChain 가짜 채팅 모델, MySQL 은 **MariaDB 10.11**, 데이터는 **가상**(상권 이름이 `가상골목 가` 처럼 시작). 그래프 · 상태 · DB · 체크포인터는 진짜로 돈다 |
| 📼 | 수업에서 실제 OpenAI 모델 · 서울시 데이터로 실행한 출력을 옮김 (`await main()` 셀 — `input()` 대화형이라 실행하지 않음) |
| `📝` | 수업 파일에서 고칠 점 · 보충 |

두 정리 노트북 모두 실제로 끝까지 실행 · 파이썬 오류 0 (에이전트의 📼 셀 1개만 실행하지 않음) — `IntegrityError` · `fields.E320` · `This field is required.` · `TypeError` · `1146` · `1142` 는 일부러 낸 결과다. 사용자 · 관리자 · DB 비밀번호와 API 키는 값을 찍지 않았다.

## 실행 방법
1. Django : `pip install django pillow beautifulsoup4` → `cd work5` → `python manage.py migrate` (새 DB 는 글이 없어 `0005` 의 `default=1` 문제가 없다) → `createsuperuser` → `runserver` → `/admin/` 에서 글 작성자 고르기
2. Django 노트북 : `pip install "Django==5.2.20" pillow beautifulsoup4 playwright` → `python -m playwright install chromium` → 실행 (약 40초) — '지난 시간과 비교' 는 저장소 구조 그대로(`../../2026-12-22/lecture/work5/`)일 때 동작
3. 에이전트 노트북 : `pip install "pydantic-ai-slim[openai]" langgraph langchain-openai langgraph-checkpoint-mysql aiomysql pymysql python-dotenv sqlglot` → MySQL(또는 MariaDB) 실행 → `.env` 에 `MYSQL_PASSWORD` (실제 모델은 `OPENAI_API_KEY`) → 위에서부터 (🧪 칸은 키 없이 약 20초). 수업 DB 로 대화형 실행은 `MYSQL_DB = 'langgraph_db'` 상태에서 `await main()`
4. 정리 환경 : Python 3.13 · Django 5.2.20 · beautifulsoup4 4.15 · `playwright 1.63` (Chromium 158) · pydantic-ai-slim 2.84.0 · langgraph 1.3.6 · langgraph-checkpoint-mysql 3.0.0 · langchain-openai 1.8.11 · aiomysql 0.3.2 · PyMySQL 1.2.4 · sqlglot 30.41 · MariaDB 10.11

## 교재 범위
| 교재 | 쪽 | 오늘 노트 |
|---|---|---|
| `교재14 · 30. Django 프레임워크` · `장고django_보충_교재수정` | 오늘 Django 내용(모델 관계 · `ForeignKey` · `on_delete`)은 **교재 · 보충에 없다** — 두 교재는 Day 071~074 에서 모두 다뤘다 | Django 노트북은 [Django 공식 문서](https://docs.djangoproject.com/en/5.2/ref/models/fields/#foreignkey)로 보충 |
| `AI Agent` 교재 | 25-2 서울시 상권 분석 멀티 에이전트 — 개발 시나리오 2단계 핵심 로직 (**p.148~149**, Day 057 에서 다룬 쪽)의 완성 코드. 이번에는 교재 PDF 를 받지 않아 새로 나간 쪽이 있는지는 확인하지 못했다 | 에이전트 정리본 전체 |

## 결과 요약
| 실습 | 결과 |
|---|---|
| 달라진 파일 | 새 파일 3개(`0005` · `0006` · `ori/post_list.html`) · `models.py` 에 `author` · `__str__` 에 `:: {self.author}` · `post_list.html` 의 `p.author` ✅ |
| `sqlmigrate` | `0005` `"author_id" integer NOT NULL REFERENCES "auth_user" ("id")` · 기존 글은 `1` 로 / `0006` `"author_id" integer NULL` |
| 1번 사용자가 없으면 | `migrate blog 0005` → **`IntegrityError`** (`author_id` 에 `1` · `auth_user` 에 1번 없음) → 사용자를 만든 뒤 적용 |
| `CASCADE` | `student` 삭제 → `(3, {'blog.Post': 2, 'auth.User': 1})` · 글 3개 → **1개** |
| `SET_NULL` | `student` 삭제 → `(1, {'auth.User': 1})` · 글 3개 그대로 · 작성자 **`None`** 2개 · `null` 없이 `SET_NULL` → `fields.E320` |
| 화면 | 작성자 `None` → 목록 · 상세 **`NONE`** (`upper`) → `default_if_none:'익명'` → `익명` · `__str__` → `[3]학생 글 1 :: None` |
| 관리자 | 작성자 비우고 저장 → **`This field is required.`** (`null=True` · `blank` 없음) · `'1111'` → 검증기 3개 모두 걸림 |
| N + 1 | 글 1 · 5 · 10 · 20개 → 쿼리 **3 · 7 · 12 · 22번** / `select_related('author')` → **2 · 2 · 2 · 2번** |
| Django 테스트 | 수업 `test_post_list` 그대로 **OK** |
| 에이전트 모델 이름 | `openai:gpt-6-luna` — pydantic-ai 2.84 의 모델 이름 목록에 있음 · 일반 답변 노드의 `gpt-5-nano` 는 **2026-12-11 지원 종료**(OpenAI 목록 · 대체 `gpt-6-luna`) |
| 에이전트 그래프 | 노드 5개 + 조건부 엣지 `chat_path` / `data_path` (`draw_mermaid` 출력) |
| PyMySQL 호환 | `escape_bytes_prefixed = 'DO NOT IMPORT THIS!!!'` (문자열) → 패치 없이 체크포인터 저장 시 **`TypeError: 'str' object is not callable`** · 패치 후 `X'…'` |
| 🧪 2턴 실행 | '안녕!' → `chat_path` · 매출 질문 → `data_path`(SQL → 실행 → 보고서) · 두 번째 질문에서 **이전 대화 2줄**을 받음 |
| 🧪 체크포인터 | `session_demo` 메시지 **4개** · 체크포인트 10개 · `session_other` 0개 |
| 🧪 연도 비교 함정 | 수업 SQL 1위 `가상골목 라`(2024년 자료 **1개 분기**) 756,645,457 → 분기 수를 맞춘 SQL 1위 `가상골목 가` 219,688,477 |
| 📼 수업 출력 | 노드 이름 · 표 이름 `seoul_trdar_selng` 이 완성본 코드와 다름(이전 버전 출력) · 1위 신우어린이공원 2024 → 2025 **약 48배** · 요약의 연도 표현이 거꾸로 · 제목 두 번 |
| 🧪 SQL 안전장치 | 수업 방식 : `DELETE` 는 commit 이 없어 되돌려짐 · **`DROP TABLE` 은 바로 확정**(`1146 … doesn't exist`) / `sqlglot` 검사 : SELECT 1개만 통과 / 읽기 전용 계정 : `1142 … command denied` |
