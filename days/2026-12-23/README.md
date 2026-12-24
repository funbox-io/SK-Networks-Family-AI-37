---
day: 075
date: 2026-12-23
weekday: 수
week: 17
phase: AI 활용 애플리케이션 개발
title: Django 5일차 — 작성자 ForeignKey(User) · 마이그레이션 0005 / 0006 · on_delete · null vs blank · N + 1 · select_related + 서울시 상권 분석 에이전트 완성본 (LangGraph 조건부 그래프 · PydanticAI 구조화 출력 · AIOMySQLSaver · SQL 안전장치)
tags: django, models, foreignkey, user, auth-user, author, one-to-many, on-delete, cascade, set-null, protect, null, blank, makemigrations, one-off-default, preserve-default, sqlmigrate, integrityerror, fields-e320, related-name, post-set, lookup-across-relationships, default-if-none, upper-filter, admin, required-field, password-validation, n-plus-1, select-related, capturequeriescontext, listview, queryset, auth-user-model, testcase, playwright, chromium, python, llm, agent, langgraph, StateGraph, conditional-edge, add_messages, checkpointer, AIOMySQLSaver, langgraph-checkpoint-mysql, thread_id, memory, pydantic-ai, Agent, output_type, structured-output, FunctionModel, defer_model_check, pydantic, BaseModel, nl2sql, text-to-sql, mysql, mariadb, aiomysql, pymysql, escape_bytes_prefixed, sqlglot, read-only-user, sql-injection, langchain-openai, ChatOpenAI, gpt-6-luna, gpt-5-nano, model-deprecation, dotenv, 서울시상권, 상권분석, 추정매출
---

# Day 075 · 2026-12-23 (수)

`AI 활용 애플리케이션 개발` · 17주차

> **한 줄 요약** — 글에 **작성자 `author = ForeignKey(User)`** 를 붙였다. 처음 만든 `0005` 는 `on_delete=CASCADE` 에 기존 글을 1번 사용자로 채우는 `default=1` 이었고, 바로 `0006` 에서 **`null=True, on_delete=SET_NULL`** 로 바꿨다. 실제로 지워 보니 `CASCADE` 는 학생을 지울 때 그 글 2개도 사라졌고(글 3개 → 1개), `SET_NULL` 은 글이 남고 작성자만 `None` 이 됐다. 1번 사용자가 없는 DB 에서는 `0005` 가 `IntegrityError` 로 멈췄다. 작성자가 없는 글은 템플릿의 `| upper` 때문에 **`NONE`** 으로 보였고, 목록은 글 20개에 쿼리 22번(N + 1)이 나가다가 `select_related('author')` 로 2번이 됐다. 어제 📝 로 적은 목록의 `post.author` → `p.author` 는 오늘 고쳐졌다.
>
> **에이전트** — 같은 날 받은 **서울시 상권 분석 에이전트 완성본**(11월에 노드 함수 주석에서 멈췄던 것)도 정리했다. 질문을 **재구성 → (데이터 질문이면) SQL 생성 → 실행 → 보고서**, (인사면) **일반 답변** 으로 보내는 LangGraph 조건부 그래프이고, 노드의 두뇌는 PydanticAI `Agent(output_type=…)`, 대화 기억은 MySQL 체크포인터다. 키 없이 가짜 모델 · 가상 데이터로 돌려 보니, 두 번째 질문에서 재구성 노드가 **이전 대화 2줄**을 받았고 같은 `thread_id` 에 메시지 4개가 쌓였다. 수업의 '에러 방지 처리' 셀을 빼면 체크포인터가 저장할 때 **`TypeError: 'str' object is not callable`** 로 멈췄다 — 최신 PyMySQL 이 그 함수를 문자열로 바꿔 두었기 때문. 수업 SQL 은 2024년 자료가 1개 분기뿐인 상권을 1위로 뽑았고(분기 수를 맞추면 순위가 바뀜), LLM 이 만든 `DROP TABLE` 은 검사 없이 그대로 실행됐다. 📝 일반 답변 노드의 `gpt-5-nano` 는 **2026-12-11 에 지원이 끝났다**.

📂 실습 노트북
- [`lecture/django_author_foreignkey.ipynb`](./lecture/django_author_foreignkey.ipynb) — 달라진 파일 · `sqlmigrate 0005` / `0006` · `IntegrityError` · `CASCADE` vs `SET_NULL` · 작성자 표시 · 관리자 · N + 1 · 테스트
- [`lecture/seoul_commercial_agent.ipynb`](./lecture/seoul_commercial_agent.ipynb) — 환경 설정 · 구조화된 출력 · 상태 · 도구 함수 · 호환 패치 · 에이전트 · 그래프 · 🧪 2턴 실행 · 체크포인터 · 연도 비교 함정 · 📼 수업 출력 · 🧪 SQL 안전장치 (수업 노트 `data_analysis_agent_완성본`)

📊 수업 파일 → [`lecture/work5/`](./lecture/work5/) — [`blog/models.py`](./lecture/work5/blog/models.py) · [`0005_post_author.py`](./lecture/work5/blog/migrations/0005_post_author.py) · [`0006_alter_post_author.py`](./lecture/work5/blog/migrations/0006_alter_post_author.py) · [`post_list.html`](./lecture/work5/blog/templates/blog/post_list.html) · [`post_detail.html`](./lecture/work5/blog/templates/blog/post_detail.html) 등 39개 (받은 그대로 · `SECRET_KEY` 값만 `****` · `db.sqlite3` · `_media` 제외)
📝 수업 노트 → [`lecture/data_analysis_agent_완성본.ipynb`](./lecture/data_analysis_agent_완성본.ipynb) (받은 그대로 · **MySQL 비밀번호 자리만 `****`**)
📊 에이전트 데이터 → 수업은 MySQL `langgraph_db.seoul_commercial`(서울시 상권분석서비스 추정매출) — 받지 못해 같은 55개 컬럼의 **🧪 가상 데이터 74행**(가상 상권 5곳 · 2024~2025년 8개 분기)으로 실행
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 10개** (`anim_01~05` Django · `anim_06~10` 에이전트 — 모든 값 · 화면은 실제 실행 결과 · 무작위 사진은 회색 대체 이미지 · 에이전트는 🧪 가상 데이터)
📖 교재 → 오늘 내용(모델 관계 · `ForeignKey` · `on_delete`)은 `교재14 · 30. Django 프레임워크` · 보충 교재에 **없다** (두 교재는 Day 071~074 에서 모두 다룸) — [Django 공식 문서](https://docs.djangoproject.com/en/5.2/ref/models/fields/#foreignkey)로 보충
📖 에이전트 교재 → `AI Agent` 교재 25-2 **p.148~149** (개발 시나리오 2단계 핵심 로직)의 완성 코드 — [Day 057 (11-27)](../2026-11-27/README.md) 에서 다룬 쪽. 이번에는 교재 PDF 를 받지 않아 새로 나간 쪽은 확인하지 못했다
⚙️ **설치 · 실행** — `pip install django pillow beautifulsoup4` → 받은 폴더에서 `migrate` → `createsuperuser` → `runserver` → `/admin/` 에서 글 작성자 선택. 노트북은 `pip install "Django==5.2.20" pillow beautifulsoup4 playwright` → `python -m playwright install chromium` (수업 폴더는 건드리지 않고 임시 복사본에서 실험)
⚙️ **에이전트 설치 · 실행** — `pip install "pydantic-ai-slim[openai]" langgraph langchain-openai langgraph-checkpoint-mysql aiomysql pymysql python-dotenv sqlglot` → MySQL(또는 MariaDB) → `.env` 에 `MYSQL_PASSWORD` (실제 모델은 `OPENAI_API_KEY`) → 정리본을 위에서부터 (🧪 칸은 키 없이 돈다)

> **받은 자료** — 12-24 에 내려받은 `work5` 와 `data_analysis_agent_완성본.ipynb`. 마이그레이션 파일과 수업 DB 기록상 `0005` · `0006` 은 12-23 수업 중에 만들고 적용했고, 에이전트 완성본도 같은 12-23 자료로 함께 정리했다.

> **출력 표시** — `$ python …` 명령과 출력 · `← 종료 코드 1` 일부러 낸 오류 · 🧪 가짜 모델(`FunctionModel`) · 가상 데이터 · MariaDB 로 실제 실행 · 📼 수업 출력 옮김 · `****` 가린 비밀번호 · `📝` 고칠 점 · 보충

---

## 1. 작성자 — `ForeignKey(User)` 로 1 : N 관계

```python
from django.contrib.auth.models import User

class Post(models.Model):
    ...
    author = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)    # 오늘 최종 모습 (0006)

    def __str__(self):
        return f'[{self.pk}]{self.title} :: {self.author}'
```

![ForeignKey 관계](./lecture/images/anim_01_foreignkey.gif)

🎬 `blog_post` 의 `author_id` 열이 `auth_user` 의 `id` 를 가리킨다 — 선생님 글 1개 · 학생 글 2개에서 `student` 를 지우면(`SET_NULL`) 학생 글 2개가 남고 `author_id` 가 `NULL` 이 된다. 행은 실제 실행에서 만든 그대로.

- 한 사용자가 여러 글을 쓰는 **1 : N** 관계 — 글 → 사용자 `post.author`, 사용자 → 글들 `user.post_set.all()`, 관계를 건너 조건 `Post.objects.filter(author__username='student')`.
- ✅ 목록 템플릿의 `{{ post.author | upper }}` 가 **`{{ p.author | upper }}`** 로 고쳐졌다 (Day 073 · 074 의 📝).

## 2. 마이그레이션 `0005` · `0006`

![마이그레이션 0005 · 0006](./lecture/images/anim_02_migration_0005_0006.gif)

🎬 `author` 를 추가하자 `makemigrations` 가 **기존 글에 넣을 값**을 물었고(수업은 `1`), 그것이 `0005` 의 `default=1, preserve_default=False` 다 → SQL 은 `"author_id" integer NOT NULL REFERENCES "auth_user" ("id")` · 기존 글은 `1` 로 채움 → 1번 사용자가 없는 복사본에서는 `IntegrityError` → 사용자를 먼저 만들자 `0005` · `0006` 적용 → `0006` 은 `NULL` 허용.

| | `0005_post_author` (09:38) | `0006_alter_post_author` (10:18) |
|---|---|---|
| 필드 | `ForeignKey(User, on_delete=CASCADE)` · `default=1` | `ForeignKey(User, null=True, on_delete=SET_NULL)` |
| SQL | `author_id integer NOT NULL REFERENCES auth_user` | `author_id integer NULL REFERENCES auth_user` |

- 📝 **1번 사용자가 없으면 `0005` 가 멈춘다** — `The row in table 'blog_post' with primary key '1' has an invalid foreign key …`. 수업 DB 에는 1번 관리자 계정이 있어서 괜찮았다. 새 DB(글 0개)로 시작하면 문제없지만, 글이 있는 DB 에 적용할 때는 사용자를 먼저 만들어야 한다.
- `on_delete` 는 SQL 에 나오지 않는다 — 사용자를 지울 때 **Django 가 파이썬에서** 관련 글을 처리한다.

## 3. `on_delete` — 사용자를 지우면 글은?

![on_delete 비교](./lecture/images/anim_03_on_delete.gif)

🎬 같은 글 3개(선생님 1 · 학생 2)에서 `student.delete()` — `CASCADE` 는 `(3, {'blog.Post': 2, 'auth.User': 1})` 로 학생 글 2개가 함께 지워져 1개가 남고, `SET_NULL` 은 `(1, {'auth.User': 1})` 로 글 3개가 그대로 남아 학생 글의 작성자가 `NULL` 이 된다.

| `on_delete` | 사용자를 지우면 | 쓰임 |
|---|---|---|
| `CASCADE` | 글도 함께 삭제 | 사용자와 운명을 같이 하는 데이터 (예 : 프로필) |
| `SET_NULL` | 글은 남고 작성자 `NULL` — **`null=True` 필수** (없으면 `fields.E320`) | 블로그 · 게시판 ('탈퇴해도 글은 남김') |
| `PROTECT` | 글이 있으면 사용자 삭제를 막음 | 지우면 안 되는 기록 |

## 4. 작성자가 없는 글 — `NONE` 으로 보인다

![작성자 표시](./lecture/images/anim_04_author_display.gif)

🎬 학생을 지운 뒤의 목록 · 상세 — 수업 템플릿 그대로는 카드 아래와 `by` 뒤에 **`NONE`**, `default_if_none:'익명'` 을 넣은 뒤에는 `익명` 이 보인다. 실제 화면 캡처.

- 📝 `upper` 필터는 `None` 을 문자열 `'None'` 으로 바꾼 뒤 대문자로 만든다 → `{{ p.author | default_if_none:'익명' | upper }}`. `__str__` 도 `[3]학생 글 1 :: None` → `{self.author or "익명"}`.
- 수업 DB 에도 작성자가 빈 글이 2개(5 · 6번) 있다.

## 5. 관리자 — `null=True` 인데 작성자가 필수?

- 📝 관리자 글쓰기에서 작성자를 비우고 저장하면 **`This field is required.`** — `null=True` 는 **DB 의 빈 값**, `blank=True` 는 **폼의 빈 칸**을 허용한다. 관리자에서도 비워 두려면 `ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)`.
- 📝 수업 관리자 계정(`james`)의 비밀번호는 숫자 4자리다. Django 비밀번호 검증기에 넣어 보면 같은 형태의 `'1111'` 이 **너무 짧음 · 너무 흔함 · 숫자뿐** 3개에 모두 걸린다 — `createsuperuser` 가 경고 후 넘어가게 해 주는 것은 수업용 DB 에서만. (저장소에는 비밀번호를 적지 않는다.)
- 📝 `from django.contrib.auth.models import User` 로도 동작하지만, 사용자 모델을 바꿀 수 있게 하려면 `ForeignKey(settings.AUTH_USER_MODEL, …)` — 마이그레이션 파일은 이미 이 방식(`swappable_dependency`)으로 만들어져 있다.

## 6. 목록의 N + 1 쿼리 — `select_related`

![N + 1 쿼리](./lecture/images/anim_05_n_plus_1.gif)

🎬 글(작성자가 모두 다름)을 1개에서 30개로 늘리며 `/blog/` 한 번에 나간 SQL 수 — 그대로면 **글 수 + 2**(목록 확인 1 · 목록 1 · 카드마다 작성자 1)로 늘고(30개 → 32번), `select_related('author')` 는 **2번**으로 일정하다.

```python
class PostList(ListView):
    model = Post
    ordering = '-pk'
    queryset = Post.objects.select_related('author')    # 📝 글 + 작성자를 JOIN 한 번에
```

---

## 서울시 상권 분석 에이전트 완성본

> [Day 057 (11-27)](../2026-11-27/README.md) 에 노드 함수 주석에서 멈췄던 수업 필기의 완성본이다. 정리본은 OpenAI 키 · 수업 데이터 없이 🧪 가짜 모델 · 가상 데이터 · MariaDB 로 실제로 돌렸다.

## 7. 에이전트 그래프 — 조건부 엣지 하나로 두 갈래

```python
graph = StateGraph(AnalysisState)
graph.add_node("rephrase", rephrase_node)            # 질문 재구성 (PydanticAI → RephraseResult)
graph.add_node("general_answer", general_answer_node) # 일반 답변 (LangChain ChatOpenAI)
graph.add_node("generate_sql", sql_generation_node)   # SQL 생성 (PydanticAI → SQLResult)
graph.add_node("execute_sql", sql_execution_node)     # SQL 실행 (aiomysql)
graph.add_node("generate_report", report_generation_node)  # 보고서 (PydanticAI → ReportResult)
graph.set_entry_point("rephrase")
graph.add_conditional_edges("rephrase", route_after_rephrase, {"data_path": "generate_sql", "chat_path": "general_answer"})
```

![에이전트 그래프](./lecture/images/anim_06_agent_graph.gif)

🎬 `graph.compile().get_graph()` 의 노드 · 엣지 그대로 — `rephrase` 뒤 조건부 엣지가 `is_data_query` 에 따라 '안녕!' 은 `chat_path`(일반 답변), 매출 질문은 `data_path`(SQL 생성 → 실행 → 보고서) 로 간다.

| 출력 형식 (`BaseModel`) | 필드 | 쓰는 노드 |
|---|---|---|
| `RephraseResult` | `rephrased_query` · `is_data_query` | 질문 재구성 → 라우팅 |
| `SQLResult` | `sql` · `explanation`(선택) | SQL 생성 |
| `ReportResult` | `title` · `content` · `conclusion` | 보고서 |

- PydanticAI 는 `output_type` 의 JSON 형식을 LLM 에 **`final_result` 도구**로 알려 주고, 답을 Pydantic 으로 검사해 틀리면 다시 묻는다 — 노드에서는 `result.output.sql` 처럼 객체로 꺼낸다.
- 📝 일반 답변 노드만 `ChatOpenAI(model="gpt-5-nano")` 다. OpenAI 지원 종료 목록에 **`gpt-5-nano` 는 2026-12-11 종료 · 대체 `gpt-6-luna`** — 완성본은 PydanticAI 쪽(`MODEL_NAME`)만 `gpt-6-luna` 로 바꿔서, 지금은 '안녕!' 같은 일반 대화에서 이 노드가 실패할 수 있다. 정리본은 `gpt-6-luna` 로 바꿨다.

## 8. 🧪 에이전트 실행 — 가짜 모델 · 가상 데이터로 2턴

![데이터 경로 실행](./lecture/images/anim_07_data_path_run.gif)

🎬 정리본의 🧪 실행 그대로 — '안녕!' 은 `[질문 재구성 노드] → [Router] 단순 대화 → [일반 답변 생성 노드]`, 매출 질문은 `[질문 재구성 노드] → [Router] 데이터 조회 → [SQL 생성 노드] → [SQL 실행 노드] → [보고서 생성 노드]` 를 지나 표가 든 보고서가 나온다.

- LLM 자리에는 PydanticAI **`FunctionModel`**(규칙대로 답하는 가짜 모델)을 `agent.override(model=…)` 로 끼웠다. 그래프 · 상태 · MySQL(MariaDB) · 체크포인터는 진짜로 돈다.
- 📝 OpenAI 키가 없으면 `Agent(...)` 를 만드는 순간 `UserError` 로 멈춘다 → `defer_model_check=True` 를 붙이면 정의는 되고 호출 때 키를 확인한다.
- 📝 수업 코드는 MySQL 비밀번호를 코드에 적고 `print(DB_URI)` 로 **비밀번호가 든 주소를 출력**했다 → `.env` 로 옮기고 출력할 때는 가린다 (올린 원본도 `****`).

## 9. 대화 기억 — `AIOMySQLSaver` · `thread_id`

![대화 기억 · 체크포인터](./lecture/images/anim_08_memory_checkpoint.gif)

🎬 `thread_id='session_demo'` 의 메시지가 첫 질문 뒤 2개 → 두 번째 질문 뒤 **4개**, 체크포인트 10개(노드마다 저장) · 다른 `thread_id='session_other'` 는 0개 — 수업의 `f"session_{emp_id}"` 가 사원마다 대화를 따로 기억하게 한다. 마지막 장면은 패치를 되돌렸을 때의 `TypeError`.

- 📝 **'에러 방지 처리' 셀은 꼭 필요하다** — 최신 PyMySQL 은 `escape_bytes_prefixed` 를 `'DO NOT IMPORT THIS!!!'` 라는 **문자열**로 바꿔 두었는데, aiomysql 0.3.2 는 바이트 값을 SQL 에 넣을 때 아직 이것을 부른다. 체크포인터는 상태를 `LONGBLOB` 으로 저장하므로 패치가 없으면 저장 단계에서 멈춘다. 그래서 체크포인터를 만들기 **전에** 실행해야 한다 (수업 노트에서는 맨 끝 셀).
- 📝 LangGraph 가 `Deserializing unregistered type __main__.ReportResult …` 경고를 낸다 — 상태에 Pydantic 객체를 넣으면 앞으로의 버전에서 되살리기가 막힐 수 있다 → `final_report` 를 `model_dump()` (dict) 로.

## 10. 결과를 믿어도 될까? — 연도 비교 함정

![연도 비교 함정](./lecture/images/anim_10_partial_year_trap.gif)

🎬 가상 골목상권 4곳의 2024 · 2025 20대 매출 합계와 분기 수 — `가상골목 라` 는 2024년 자료가 **1개 분기**뿐이라 수업 SQL(연 합계 차이)로는 1위(756,645,457)지만, 두 해 모두 4개 분기인 상권만 비교하면 1위가 `가상골목 가`(219,688,477)로 바뀐다.

```sql
-- 📝 두 해의 분기 수를 같이 보고, 이름이 아닌 상권 코드로 묶기
SELECT TRDAR_CD, TRDAR_CD_NM,
  COUNT(DISTINCT CASE WHEN STDR_YYQU_CD LIKE '2024%' THEN STDR_YYQU_CD END) AS 분기_2024,
  COUNT(DISTINCT CASE WHEN STDR_YYQU_CD LIKE '2025%' THEN STDR_YYQU_CD END) AS 분기_2025, …
FROM seoul_commercial WHERE TRDAR_SE_CD_NM = '골목상권'
GROUP BY TRDAR_CD, TRDAR_CD_NM
HAVING 분기_2024 = 4 AND 분기_2025 = 4
ORDER BY DIFF_2025_2024 DESC LIMIT 3;
```

**📼 수업 출력 읽기**
- 📝 출력의 노드 이름(`[Node: Query Rephrasing (PydanticAI Sync)]`) · 문구와 SQL 의 표 이름 **`seoul_trdar_selng`** 이 완성본 코드(`[질문 재구성 노드] 작동 중 ...` · `TABLE_NAME = "seoul_commercial"`)와 다르다 — **이전 버전 코드로 실행한 출력**이다.
- 라우팅은 의도대로 : '안녕!' → `is_data_query: False`, 매출 질문 → `True`.
- 📝 1위 `신우어린이공원` 은 2024년 95,353,005 → 2025년 4,554,506,000 으로 **약 48배** — 위 `가상골목 라` 처럼 2024년 분기 자료가 적어서일 수 있어 분기 수 확인이 필요하다.
- 📝 요약의 '**2025년 대비 2024년** 매출 증가액' 은 거꾸로다(질문은 2024년 대비 2025년) · 제목이 두 번(`###` + `#`) 나온다 — 보고서 에이전트가 만든 문장이라 숫자가 맞아도 말이 틀릴 수 있다.

## 11. 🧪 SQL 안전장치 — LLM 이 만든 SQL 을 그대로 실행하면

![SQL 안전장치](./lecture/images/anim_09_sql_guard.gif)

🎬 ① 수업 코드로 실행 : `DELETE` 는 commit 이 없어 되돌려졌지만 **`DROP TABLE` 은 DDL 이라 바로 확정**되어 `1146 … doesn't exist` ② `sqlglot` 검사 : `DELETE` · `DROP` · `SELECT 1; DROP …` · 오타 SQL 을 모두 막고 `SELECT` 1개만 통과 ③ 읽기 전용 계정 : 서버가 `1142 … command denied` 로 거부, 표는 74행 그대로.

- 📝 수업의 `execute_sql_query` · `get_db_schema_info` 는 **연결을 닫지 않는다** (`# conn = None` · `finally` 없음) → `finally: conn.close()`.
- 📝 SQL 실행 오류는 문자열로 돌아오는데 노드가 `[]` 로 바꿔 버려, 보고서 노드가 '데이터 0건' 으로 보고서를 지어낼 수 있다 → 오류를 상태에 남기기.
- 📝 LLM 이 만든 SQL 은 **실행 전 검사**(`SELECT` 1개만) + **읽기 전용 DB 계정** 두 겹으로. 체크포인터(쓰기)와 분석 조회(읽기)는 계정을 나눈다.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| `ForeignKey` | 다른 표의 `id` 를 가리키는 열(`author_id`) · 1 : N · `post.author` / `user.post_set` / `author__username` |
| 마이그레이션 | 기존 행이 있는데 비울 수 없는 열 → 일회성 기본값(`default=1`) · 그 값의 사용자가 있어야 함 |
| `on_delete` | `CASCADE`(같이 삭제) · `SET_NULL`(`null=True` 필수) · `PROTECT`(삭제 막음) |
| `null` vs `blank` | `null` = DB 의 NULL · `blank` = 폼에서 비워도 됨 — 관리자에서 선택 사항으로 하려면 둘 다 |
| 템플릿 | 비어 있을 수 있는 관계는 `default_if_none` · `{% if %}` |
| 성능 | 목록에서 관계를 따라가면 N + 1 → `select_related`(FK) · `prefetch_related`(역방향 · M : N) |
| LangGraph | 노드 = 일하는 함수 · 상태 = 공유 화이트보드 · `add_conditional_edges` 로 갈림길 · 노드는 바꿀 필드만 dict 로 |
| PydanticAI | `Agent(model, output_type=BaseModel)` → 검사된 객체 · `defer_model_check` · 테스트는 `FunctionModel` / `agent.override` |
| 체크포인터 | `compile(checkpointer=…)` · `thread_id` 별로 상태 저장 · `aget_state` 로 확인 · aiomysql + 최신 PyMySQL 은 패치 필요 |
| NL2SQL | 스키마 + 컬럼 매핑 + 규칙을 프롬프트에 · 결과는 분기 수 · 코드로 검증 · 실행 전 검사 + 읽기 전용 계정 |
| 운영 | 비밀번호 · 키는 `.env` · 출력에서 가림 · 모델 지원 종료일 확인 (`gpt-5-nano` 2026-12-11) |

## 🔁 복습

**수업 파일 · 교재에서 고칠 점 (📝)**
- [x] `post_list.html` : `{{ post.author | upper }}` → `{{ p.author | upper }}` — 오늘 수업에서 고쳐짐 ✅
- [x] `0005_post_author` : `default=1` 은 1번 사용자가 있어야 적용됨 (없으면 `IntegrityError`)
- [x] `models.py` : `null=True` 만 있어 관리자에서 작성자 필수 → `blank=True`
- [x] 템플릿 : 작성자 `None` → `NONE` → `default_if_none:'익명'`
- [x] `models.py` `__str__` : `:: None` → `{self.author or "익명"}`
- [x] `views.py` `PostList` : N + 1 → `queryset = Post.objects.select_related('author')`
- [x] `models.py` : `User` 직접 import → `settings.AUTH_USER_MODEL` 권장
- [x] 관리자 비밀번호 : 숫자 4자리는 검증기 3개에 걸림 — 수업용에서만 · 저장소에 적지 않음

**에이전트 수업 노트에서 고칠 점 (📝)**
- [x] MySQL 비밀번호를 코드에 적고 `print(DB_URI)` 로 출력 → `.env` · 출력 가림 (올린 원본도 `****`)
- [x] `general_answer_node` 의 `gpt-5-nano` → 2026-12-11 지원 종료 · 대체 `gpt-6-luna`
- [x] `Agent(...)` 3개 → 키가 없으면 정의 단계에서 멈춤 → `defer_model_check=True`
- [x] '에러 방지 처리' 셀이 맨 끝 → 체크포인터를 만들기 전에 (없으면 `TypeError`)
- [x] 도구 함수 2개가 연결을 닫지 않음 → `finally: conn.close()`
- [x] SQL 실행 오류 → `[]` 로 숨김 → 오류를 상태에 남기기
- [x] LLM 이 만든 SQL 을 그대로 실행 → `sqlglot` 검사 + 읽기 전용 계정
- [x] 수업 출력 : 이전 버전 코드의 출력(표 이름 `seoul_trdar_selng`) · 요약 연도 거꾸로 · 제목 두 번 · 1위 48배 → 분기 수 확인 · `TRDAR_CD` 로 묶기
- [x] 상태에 Pydantic 객체(`final_report`) → 체크포인트 경고 → `model_dump()`

**직접 해본 것**
- 어제 폴더와 `ast` 비교 · `sqlmigrate 0005` / `0006`
- 사용자 없이 글을 만든 DB 에 `0005` 적용(`IntegrityError`) → 사용자 생성 후 적용
- `models.py` 를 `CASCADE` 로 바꾼 복사본 vs 수업 `SET_NULL` 복사본에서 같은 사용자 삭제 · `null` 없는 `SET_NULL` → `fields.E320`
- BeautifulSoup 으로 목록 · 상세의 작성자 글자 확인 · Playwright 로 관리자에서 작성자 비우고 저장 · 비밀번호 검증기
- `CaptureQueriesContext` 로 글 수별 쿼리 수 · `select_related` 전 / 후 · 수업 테스트 실행
- PydanticAI 모델 이름 목록에서 `gpt-6-luna` 확인 · `model_json_schema()` · 검사 오류
- MariaDB 10.11 에 데모 DB · 55개 컬럼 가상 표(74행) → `FunctionModel` 3개 + 가짜 채팅 모델로 2턴 · `aget_state` / `aget_state_history`
- 패치를 되돌려 `TypeError` 재현 · 분기 수를 맞춘 SQL 비교
- 수업 방식으로 `DELETE` · `DROP TABLE` 실행 · `sqlglot` 검사 · 읽기 전용 계정(`GRANT SELECT`)

**막혔던 부분 / 질문**
- [ ] 글쓰기 화면을 관리자 대신 직접 만들면(`CreateView`) 작성자를 **로그인한 사용자로 자동** 넣을 수 있을까? (`form.instance.author = self.request.user`)
- [ ] 상세 템플릿의 `{% if user.is_authenticated and user == post.author %}` 수정 버튼은 언제 쓰게 될까?
- [ ] 카테고리 · 태그는 `ForeignKey` 일까 `ManyToManyField` 일까?
- [ ] 댓글(`comment_set`)도 글 · 사용자 두 곳을 가리키는 `ForeignKey` 두 개일까?
- [ ] 진짜 `gpt-6-luna` 는 '분기 수를 확인하라' 는 규칙을 프롬프트에 넣으면 지킬까? (⏳ 키가 있을 때)
- [ ] 일반 답변 노드가 `state.messages` 전체를 받는데, 대화가 길어지면 토큰을 어떻게 줄일까? (`trim_messages`)
- [ ] 보고서 에이전트의 문장 오류(연도 거꾸로)는 검사 노드를 하나 더 두면 잡을 수 있을까?
- [ ] 이 에이전트를 웹 화면(교재 p.150~ 3단계)에 붙이면 사원 번호 대신 로그인 사용자로 `thread_id` 를 정할 수 있을까?

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Django 문서 — [`ForeignKey`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#foreignkey) · [`on_delete`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#django.db.models.ForeignKey.on_delete) · [`null`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#null) · [`blank`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#blank) · [관계를 건너는 조회](https://docs.djangoproject.com/en/5.2/topics/db/queries/#lookups-that-span-relationships)
- Django 문서 — [마이그레이션](https://docs.djangoproject.com/en/5.2/topics/migrations/) · [`select_related`](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#select-related) · [DB 접근 최적화](https://docs.djangoproject.com/en/5.2/topics/db/optimization/) · [`default_if_none`](https://docs.djangoproject.com/en/5.2/ref/templates/builtins/#default-if-none) · [사용자 모델 참조 (`AUTH_USER_MODEL`)](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/#referencing-the-user-model) · [비밀번호 검증](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/#password-validation)
- 도구 — [Playwright for Python](https://playwright.dev/python/) · [Beautiful Soup 문서](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- LangGraph — [개요](https://docs.langchain.com/oss/python/langgraph/overview) · [Persistence (체크포인터 · thread)](https://docs.langchain.com/oss/python/langgraph/persistence) · [langgraph-checkpoint-mysql (PyPI)](https://pypi.org/project/langgraph-checkpoint-mysql/)
- Pydantic AI — [문서](https://ai.pydantic.dev/) · [테스트 (`TestModel` · `FunctionModel` · `override`)](https://ai.pydantic.dev/testing/)
- OpenAI — [지원 종료 목록 (Deprecations)](https://developers.openai.com/api/docs/deprecations) · [GPT-5 Nano 지원 종료일 2026-12-11](https://aiengineerguide.com/tools/model-retirements/gpt-5-nano/)
- DB · SQL — [aiomysql](https://aiomysql.readthedocs.io/) · [sqlglot (PyPI)](https://pypi.org/project/sqlglot/) · [MySQL `GRANT`](https://dev.mysql.com/doc/refman/8.4/en/grant.html) · [OWASP LLM01 프롬프트 인젝션](https://genai.owasp.org/llmrisk/llm01-prompt-injection/)
- 데이터 출처 — [서울 열린데이터광장 · 서울시 상권분석서비스(추정매출-상권)](https://data.seoul.go.kr/dataList/OA-15572/S/1/datasetView.do)
