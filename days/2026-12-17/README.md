---
day: 071
date: 2026-12-17
weekday: 목
week: 16
phase: AI 활용 애플리케이션 개발
title: Django 1일차 — MTV 구조 · startproject · startapp · 프로젝트 폴더 구조 · settings.py(INSTALLED_APPS · SECRET_KEY · DEBUG · 언어 · 시간대) · runserver · Post 모델 · makemigrations · migrate · ORM · 관리자 페이지
tags: django, python, web, backend, mtv, mvc, django-admin, startproject, startapp, manage-py, settings, installed-apps, secret-key, debug, allowed-hosts, sqlite, runserver, urlconf, 404, model, charfield, textfield, datetimefield, auto-now-add, str, makemigrations, sqlmigrate, migrate, showmigrations, orm, queryset, integrityerror, validationerror, full-clean, timezone, use-tz, createsuperuser, admin, admin-site-register, diffsettings, check-deploy, playwright, chromium
---

# Day 071 · 2026-12-17 (목)

`AI 활용 애플리케이션 개발` · 16주차

> **한 줄 요약** — **Django** 첫날. 수업 프로젝트 `work5/` (프로젝트 `django_project` + 앱 `blog` · `single_pages`) 를 같은 명령으로 다시 만들어 비교하니 21개 파일 중 **18개가 명령이 만든 그대로**였고, 직접 바꾼 곳은 `INSTALLED_APPS` 와 `blog/models.py` 의 `Post` 모델뿐이었다. `makemigrations` 로 다시 만든 `0001_initial.py` 는 수업 파일과 코드가 같았고, `migrate` 하면 `blog_post` 를 포함한 테이블 **12개**가 생긴다. 개발 서버에 Chromium 으로 접속하면 `/` 는 로켓 환영 화면(200), `/blog/` 는 **404**(아직 `urls.py` 에 연결 안 함), `/admin/` 은 로그인 화면으로 302. ORM 으로 글을 넣어 보니 `created_at` 을 빼면 **IntegrityError**, 40자 제목은 SQLite 에 **그대로 저장**되고 `full_clean()` 만 잡아냈으며, `__str__` 이 없어 shell · 관리자 목록이 모두 `Post object (1)` 로 보였다. 수업 `admin.py` 가 비어 있어 관리자에 Blog 메뉴도 없었다.

📂 실습 노트북
- [`lecture/django_project_structure.ipynb`](./lecture/django_project_structure.ipynb) — MTV · 폴더 구조 · 같은 명령으로 다시 만들어 비교 · settings.py · 앱 등록 · runserver · check --deploy
- [`lecture/django_model_migration_admin.ipynb`](./lecture/django_model_migration_admin.ipynb) — Post 모델 · makemigrations · sqlmigrate · migrate · ORM 실험 · 관리자 로그인 · 고쳐 보기

📊 수업 파일 → [`lecture/work5/`](./lecture/work5/) — [`manage.py`](./lecture/work5/manage.py) · [`settings.py`](./lecture/work5/django_project/settings.py) · [`urls.py`](./lecture/work5/django_project/urls.py) · [`blog/models.py`](./lecture/work5/blog/models.py) · [`blog/migrations/0001_initial.py`](./lecture/work5/blog/migrations/0001_initial.py) 외 (받은 그대로 · `SECRET_KEY` 값만 `****` · `db.sqlite3` 는 관리자 계정이 들어 있어 제외)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값 · 화면은 Django 5.2.20 명령과 Chromium 을 실제로 실행한 결과)
📖 교재 → 이번 수업은 **교재 PDF 없이 프로젝트 폴더만** 받았다 (Django 공식 문서 · 튜토리얼 링크를 아래에 정리)
⚙️ **설치 · 실행** — `pip install django` → 받은 폴더에서 `python manage.py migrate` → `createsuperuser` → `runserver`. 노트북은 `pip install "Django==5.2.20" playwright` → `python -m playwright install chromium` → 노트북 옆에 `work5/` 를 두고 실행 (수업 폴더는 건드리지 않고 임시 복사본에서 실험)

> **출력 표시** — `$ python manage.py …` 실행한 명령과 그 출력 · `--- 제목 ---` shell 코드 출력 · `<가림>` 비밀 키 · `📝` 고칠 점 · 보충

---

## 1. Django · MTV 구조

| 부분 | 하는 일 | 파일 |
|---|---|---|
| URLconf | 주소 → View 연결 | `urls.py` |
| **M**odel | DB 테이블 설계 · ORM | `models.py` |
| **T**emplate | 화면 HTML 틀 | `templates/` |
| **V**iew | 요청 → (Model · Template) → 응답 | `views.py` |

MVC 와 비교하면 Django 의 View ≈ Controller, Template ≈ View. 오늘은 **프로젝트 · 앱 · 설정 · Model · 관리자** 까지, 다음은 URL · View · Template.

## 2. 프로젝트와 앱 만들기

```bash
django-admin startproject django_project .   # 프로젝트 (끝의 . = 지금 폴더에)
python manage.py startapp blog               # 앱 = 기능 단위
python manage.py startapp single_pages
```

![프로젝트 폴더가 생기는 과정](./lecture/images/anim_01_project_tree.gif)

🎬 빈 폴더에서 수업 명령을 차례로 실행하며 실제로 생긴 파일(주황) · 바뀐 파일(분홍)과 터미널 출력을 그렸다. `startproject` 가 `manage.py` + 설정 폴더 5개 파일, `startapp` 이 앱마다 7개 파일을 만든다. `makemigrations` 는 `0001_initial.py` 와 함께 **빈 `db.sqlite3`(0 bytes)** 도 만들고(DB 기록 확인을 위해 접속), 테이블은 `migrate` 가 채운다(132 KB — 수업 폴더 DB 와 같은 크기).

- 수업 폴더 21개 파일을 새로 만든 것과 문법 트리(`ast`)로 비교 → **18개 그대로**, 바꾼 곳은 `INSTALLED_APPS` 에 `'blog'` · `'single_pages'` 추가와 `models.py` 의 `Post` 뿐.
- 📝 `startproject django_project` 처럼 **끝의 `.` 을 빼면** `django_project/django_project/settings.py` 로 한 단계 깊어진다.
- 이 정리 환경은 `black` 이 깔려 있어 Django 가 새 파일을 큰따옴표로 만든다 — 수업 파일(작은따옴표)과 뜻은 같다.

## 3. `settings.py`

| 설정 | 수업 값 | 📝 |
|---|---|---|
| `SECRET_KEY` | `'django-insecure-…'` | **저장소에 올리면 안 됨** → 이 사본은 `****` 로 가림 · 실제로는 환경변수 / `.env` |
| `DEBUG` · `ALLOWED_HOSTS` | `True` · `[]` | 개발용 그대로 OK · 배포 시 `False` + 도메인 (`check --deploy` 경고 7개) |
| `INSTALLED_APPS` | 기본 6개 + `blog` · `single_pages` | 등록을 빼면 `No installed app with label 'blog'.` · `No changes detected` |
| `DATABASES` | SQLite `db.sqlite3` | 설치 없는 파일 DB |
| `LANGUAGE_CODE` · `TIME_ZONE` | `'en-us'` · `'UTC'` | `'ko-kr'` · `'Asia/Seoul'` → 관리자 한국어 · 한국 시간 (§7) |

`python manage.py diffsettings` 로 기본값과 다른 설정만 볼 수 있다.

## 4. 개발 서버

![runserver 주소별 응답](./lecture/images/anim_02_runserver_urls.gif)

🎬 `runserver` 를 띄우고 Chromium 으로 세 주소를 열며 받은 실제 화면과 서버 접속 기록. 복사본에는 DB 가 없어 `You have 19 unapplied migration(s)` 경고가 먼저 나온다(기본 앱 18개 + blog 1개).

| 주소 | 결과 | 이유 |
|---|---|---|
| `/` | 200 · 로켓 *The install worked successfully!* | `DEBUG=True` 이고 `urls.py` 에 `admin/` 뿐일 때 나오는 환영 화면 |
| `/blog/` | **404** · `tried … 1. admin/` | 📝 앱은 만들었지만 `urls.py` 에 연결 안 함 → 다음 단계 `include('blog.urls')` |
| `/admin/` | 302 → `/admin/login/?next=/admin/` | 로그인 필요 |

## 5. Post 모델 → 마이그레이션 → 테이블

```python
class Post(models.Model):
    title = models.CharField(max_length=30)
    content = models.TextField()
    created_at = models.DateTimeField()
    # author: 추후 작성 예정
```

![모델 → 테이블](./lecture/images/anim_03_model_to_table.gif)

🎬 모델 필드 한 줄이 ② `0001_initial.py` 의 `CreateModel` 항목 → ③ `sqlmigrate` 의 SQL 열 → ④ `migrate` 뒤 실제 `blog_post` 테이블 열로 이어지는 것을 따라간다. 모델에 없는 `id` 는 `BigAutoField` 로 자동으로 붙고, 모든 열이 `NOT NULL` 이다.

| 명령 | 결과 |
|---|---|
| `makemigrations` | `blog/migrations/0001_initial.py` · `+ Create model Post` — 수업 파일과 코드 동일 |
| `sqlmigrate blog 0001` | `CREATE TABLE "blog_post" ("id" integer NOT NULL PRIMARY KEY AUTOINCREMENT, "title" varchar(30) NOT NULL, "content" text NOT NULL, "created_at" datetime NOT NULL)` |
| `migrate` · `showmigrations` | 19개 적용 · 테이블 12개 (`auth_*` · `django_*` · `blog_post` · `sqlite_sequence`) · `[X] 0001_initial` |

## 6. ORM — `python manage.py shell`

![ORM 실험](./lecture/images/anim_04_orm_checks.gif)

🎬 shell 에서 한 줄씩 실행하며 `blog_post` 테이블이 바뀌는 모습. 초록 = 저장 성공, 빨강 = 에러, 노랑 = 경고.

| 코드 | 결과 | 📝 |
|---|---|---|
| `Post.objects.create(…, created_at=timezone.now())` → `Post.objects.all()` | `<QuerySet [<Post: Post object (1)>]>` | `__str__` 이 없어 제목이 안 보임 |
| `created_at` 빼고 `create` | **IntegrityError** `NOT NULL constraint failed: blog_post.created_at` | 작성 시각은 `auto_now_add=True` 로 자동 |
| `created_at=datetime(2026,12,17,9,0)` | **RuntimeWarning** naive datetime … time zone support is active | `USE_TZ=True` 면 `timezone.now()` |
| `title="가" * 40` | **40자 그대로 저장** → `full_clean()` 은 `ValidationError … at most 30 characters (it has 40)` | SQLite 는 varchar 길이를 검사하지 않음 — 검사는 Django(관리자 · 폼) |
| `filter(title__contains="글")` · `order_by("-created_at")` · `update` · `delete` | `LIKE %글%` · `(1, {'blog.Post': 1})` | `.query` 로 SQL 확인 |

Django **5.2** 부터 `shell` 이 모델을 자동으로 import 한다 (`7 objects imported automatically`).

## 7. 관리자 페이지

![관리자 페이지](./lecture/images/anim_05_admin_flow.gif)

🎬 `createsuperuser` 로 만든 계정으로 Chromium 에서 로그인한 실제 화면. 📝 수업 `blog/admin.py` 는 비어 있어 **Blog 메뉴가 없다** → `admin.site.register(Post)` 를 넣자 BLOG › Posts 와 글 쓰기 화면(Title · Content · Created at)이 생겼고, 저장한 글은 `Post object (1)` 로 보인다. 아래 세 가지를 고친 뒤에는 한국어 화면에 `[1] 관리자에서 쓴 글` 처럼 제목이 보이고, 글 쓰기 화면에서 Created at 칸이 사라진다.

```python
created_at = models.DateTimeField(auto_now_add=True)   # → 0002_alter_post_created_at.py
def __str__(self):
    return f'[{self.pk}] {self.title}'                  # 마이그레이션 없음 (메서드)
# settings.py : LANGUAGE_CODE = 'ko-kr' · TIME_ZONE = 'Asia/Seoul'
```

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| 프로젝트 · 앱 | `startproject 이름 .` (점 주의) · `startapp` 뒤 **`INSTALLED_APPS` 등록** |
| settings | `SECRET_KEY` 는 비밀 · `DEBUG` 는 개발용 · `ko-kr` / `Asia/Seoul` |
| runserver | `urls.py` 에 없는 주소는 404 — 앱 연결은 `include()` (다음 수업) |
| 모델 | 클래스 = 테이블 · 필드 = 열 · `id` 자동 · 기본 `NOT NULL` |
| 마이그레이션 | `makemigrations`(기록 만들기) → `migrate`(DB 에 적용) · 메서드 변경은 기록 없음 |
| ORM | `create` · `all` · `filter(필드__조건)` · `order_by` · `update` · `delete` · `full_clean()` 은 직접 불러야 검사 |
| 관리자 | `createsuperuser` → `admin.site.register(모델)` · `__str__` 로 목록 이름 |

## 🔁 복습

**수업 파일에서 고칠 점 (📝)**
- [x] `settings.py` : `SECRET_KEY` 가 코드에 그대로 → 저장소 사본은 `****` · 실제 서비스는 환경변수 / `.env` (`.gitignore`)
- [x] `settings.py` : `en-us` · `UTC` → `ko-kr` · `Asia/Seoul` (관리자 한국어 · `timezone.localtime()` 한국 시간)
- [x] `blog/models.py` : `created_at = DateTimeField()` → 빼먹으면 IntegrityError → `auto_now_add=True`
- [x] `blog/models.py` : `__str__` 없음 → shell · 관리자 목록이 `Post object (n)`
- [x] `blog/admin.py` : 비어 있음 → `admin.site.register(Post)`
- [x] `urls.py` : `admin/` 만 → `/blog/` 404 (다음 단계 앱 URL 연결)
- [x] `db.sqlite3` · `__pycache__` : 관리자 계정 · 자동 생성 파일 → 저장소에 올리지 않음 (`.gitignore`)

**직접 해본 것**
- 빈 폴더에서 `startproject` · `startapp` 을 다시 실행해 수업 폴더 21개 파일과 `ast` 로 비교 · 끝의 `.` 을 뺀 경우
- `diffsettings` · 앱 등록을 뺀 `makemigrations` · `runserver` 를 띄워 Chromium 으로 `/` · `/blog/` · `/admin/` 접속 · `check --deploy`
- `0001_initial.py` 를 지우고 다시 만들어 비교 · `sqlmigrate` · `migrate` · `sqlite3` 로 테이블 · 열 확인
- shell 로 `create` · IntegrityError · naive datetime · 40자 제목 · `full_clean` · `filter` · `update` · `delete`
- `createsuperuser --noinput` → 관리자 로그인 → `register` → 글 쓰기 → `__str__` · `auto_now_add` · `ko-kr` 적용 후 다시 확인

**막혔던 부분 / 질문**
- [ ] `# author: 추후 작성 예정` — `ForeignKey(User, on_delete=models.CASCADE)` 로 바꾸면 이미 있는 글의 작성자는 어떻게 채울까? (makemigrations 가 기본값을 물어봄)
- [ ] `single_pages` 앱은 모델 없이 `views.py` · 템플릿만으로 대문 · 자기소개 페이지를 만드는 걸까?
- [ ] `blog/urls.py` 를 만들고 `include()` 로 연결하면 `/blog/` 에 글 목록을 어떻게 보여 줄까? (ListView · 템플릿)
- [ ] SQLite 가 아니라 MySQL 을 쓰면 40자 제목은 DB 에서 막힐까? (`STRICT_TRANS_TABLES`)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Django 문서 — [튜토리얼 1 (프로젝트 · 앱)](https://docs.djangoproject.com/en/5.2/intro/tutorial01/) · [튜토리얼 2 (모델 · 관리자)](https://docs.djangoproject.com/en/5.2/intro/tutorial02/) · [settings 목록](https://docs.djangoproject.com/en/5.2/ref/settings/) · [배포 체크리스트](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
- Django 문서 — [모델](https://docs.djangoproject.com/en/5.2/topics/db/models/) · [필드 종류](https://docs.djangoproject.com/en/5.2/ref/models/fields/) · [마이그레이션](https://docs.djangoproject.com/en/5.2/topics/migrations/) · [쿼리 만들기 (ORM)](https://docs.djangoproject.com/en/5.2/topics/db/queries/) · [시간대](https://docs.djangoproject.com/en/5.2/topics/i18n/timezones/)
- Django 문서 — [django-admin · manage.py 명령](https://docs.djangoproject.com/en/5.2/ref/django-admin/) · [관리자 사이트](https://docs.djangoproject.com/en/5.2/ref/contrib/admin/) · [Django 5.2 릴리스 노트 (shell 자동 import)](https://docs.djangoproject.com/en/5.2/releases/5.2/)
- 도구 — [Playwright for Python](https://playwright.dev/python/)
