# 2026-12-17 수업 실습 — Django 1일차 : 프로젝트 · 앱 · settings.py · runserver · Post 모델 · 마이그레이션 · ORM · 관리자

| 파일 | 내용 |
|---|---|
| [`work5/`](./work5/) | 수업 Django 프로젝트 원본 — `manage.py` · `django_project/`(settings · urls · wsgi · asgi) · 앱 `blog/`(Post 모델 · `migrations/0001_initial.py`) · 앱 `single_pages/` (Django 5.2.20 으로 생성) |
| `work5/django_project/settings.py` | 📝 `SECRET_KEY` 값만 `'django-insecure-****'` 로 가렸다 (나머지는 받은 그대로) |
| `work5/blog/models.py` | `Post` — `title = CharField(max_length=30)` · `content = TextField()` · `created_at = DateTimeField()` · `# author: 추후 작성 예정` |
| [`django_project_structure.ipynb`](./django_project_structure.ipynb) | MTV 구조 → 수업 폴더 구조 · 파일 역할 → **같은 명령으로 다시 만들어 비교**(바꾼 곳은 INSTALLED_APPS · models.py 두 곳) · 끝의 `.` → `diffsettings` 로 settings 읽기 · **앱 등록을 빼면** → **runserver + Chromium 접속** (`/` 200 · `/blog/` 404 · `/admin/` 302) · `check --deploy` |
| [`django_model_migration_admin.ipynb`](./django_model_migration_admin.ipynb) | Post 모델 = 테이블 설계도 → **makemigrations 로 0001 다시 만들기(수업 파일과 같음)** · sqlmigrate · migrate · 12개 테이블 → **ORM 실험**(IntegrityError · naive datetime · 40자 제목) → **관리자 로그인 · Post 등록 · 글 쓰기** → `__str__` · `auto_now_add` · `ko-kr` 로 고쳐 보기 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값 · 화면은 Django 명령과 Chromium 을 실제로 실행한 결과 |

**올리지 않은 것** — `db.sqlite3` (수업 중 만든 **관리자 계정의 아이디 · 비밀번호 해시**가 들어 있음 → `python manage.py migrate` 로 다시 만든다) · `__pycache__/` (자동 생성 `.pyc`) · `.vscode/settings.json` (편집기의 conda 환경 설정). 수업 `.py` 파일은 `SECRET_KEY` 한 줄 말고는 받은 그대로(CRLF 줄바꿈 포함)이고, 고칠 점은 노트북의 📝 에 적었다. 노트북은 수업 폴더를 건드리지 않고 임시 복사본(`_work_a/` · `_work_b/`)에서 실험한 뒤 지운다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ python manage.py …` | 실행한 명령 — 그 아래 줄이 실제 출력 (`← 종료 코드 2` 는 명령이 에러로 끝남) |
| `--- 제목 ---` | `python manage.py shell -c "…"` 로 실행한 ORM 코드의 출력 |
| `<가림>` · `<프로젝트 폴더>` | 비밀 키 · 내 컴퓨터 경로를 감춘 자리 |
| `📝` | 수업 파일에서 고칠 점 · 보충 |

두 노트북 모두 실제로 끝까지 실행 · 오류(파이썬) 0 — `IntegrityError` · `ValidationError` · `No installed app` 은 일부러 낸 에러다.

## 실행 방법
1. 수업 방식 : 가상환경 → `pip install django` → `django-admin startproject django_project .` → `python manage.py startapp blog` → `settings.py` 에 앱 등록 → `models.py` 작성 → `makemigrations` → `migrate` → `createsuperuser` → `runserver` → `http://127.0.0.1:8000/admin/`
2. 이 폴더를 받아서 : `cd work5` → `python manage.py migrate` (빈 `db.sqlite3` 생성) → `python manage.py createsuperuser` → `python manage.py runserver`
3. 노트북 : `pip install "Django==5.2.20" playwright` → `python -m playwright install chromium` → 노트북 옆에 `work5/` → 위에서부터 실행 (각 20~30초)
4. 정리 환경 : Python 3.13 · Django 5.2.20 · `playwright 1.63` (Chromium 158) — 수업 파일의 `.pyc` 는 Python 3.11

## 결과 요약
| 실습 | 결과 |
|---|---|
| 다시 만들기 | 수업 파일 21개 중 **18개가 `startproject` · `startapp` 결과 그대로** · 바꾼 곳은 `INSTALLED_APPS`(+`blog` · `single_pages`) · `models.py`(Post) · `0001_initial.py` 는 makemigrations 결과 |
| 끝의 `.` | 빼면 `django_project/django_project/settings.py` 로 한 단계 깊어짐 |
| 앱 등록 빼기 | `makemigrations blog` → `No installed app with label 'blog'.` · 전체 → `No changes detected` |
| runserver | `You have 19 unapplied migration(s)` (DB 없음) · `/` → 200 로켓 환영 화면 · `/blog/` → **404** (`1. admin/` 만 시도) · `/admin/` → 302 → 로그인 200 |
| check --deploy | 경고 7개 — W004 · W008 · W009(SECRET_KEY) · W012 · W016 · W018(DEBUG) · W020(ALLOWED_HOSTS) |
| makemigrations | 다시 만든 `0001_initial.py` 가 수업 파일과 **코드 동일** (다른 것은 첫 줄 만든 시각) · 빈 `db.sqlite3`(0 bytes)도 이때 생김 |
| sqlmigrate · migrate | `CREATE TABLE "blog_post" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(30) NOT NULL, "content" text NOT NULL, "created_at" datetime NOT NULL)` · 테이블 12개 (수업 DB 와 같음) · 132 KB |
| ORM | `create` → `<QuerySet [<Post: Post object (1)>]>` · `created_at` 빼면 **IntegrityError NOT NULL** · naive datetime → **RuntimeWarning** · 40자 제목은 **SQLite 에 그대로 저장** → `full_clean()` 이 ValidationError |
| 관리자 | 수업 `admin.py` 는 비어 있어 Blog 메뉴 없음 → `admin.site.register(Post)` 뒤 BLOG › Posts · 글 쓰기 3칸 · 목록 `Post object (4)` |
| 고친 뒤 | `0002_alter_post_created_at.py` (`__str__` 은 마이그레이션 없음) · 목록 `[1] 첫 번째 글` · 한국어 관리자 `변경할 post 선택` · `created_at` 자동 · 한국 시간 `+09:00` · `최대 30 개의 글자` |
