# 2026-12-21 수업 실습 — Django 3일차 : 정적 파일 · Bootstrap · ListView / DetailView · 대문 / 자기소개 · ImageField · 미디어 파일

| 파일 | 내용 |
|---|---|
| [`work5/`](./work5/) | 수업 Django 프로젝트 원본 — [Day 072](../../2026-12-18/lecture/work5/) 에 이어서 Bootstrap 정적 파일 · `post_list.html` / `post_detail.html` · 클래스 view · `single_pages`(대문 · 자기소개) · `head_image` · `MEDIA` 설정 추가 (33개 파일) |
| `work5/django_project/settings.py` | 📝 `SECRET_KEY` 값만 `'django-insecure-****'` 로 가렸다 (나머지는 받은 그대로) |
| `work5/blog/static/blog/bootstrap/` | Bootstrap **v4.5.2** `bootstrap.min.css` · `.map` (MIT 라이선스 · 받은 그대로) |
| [`django_static_bootstrap_cbv.ipynb`](./django_static_bootstrap_cbv.ipynb) | 지난 시간과 달라진 파일 → **사이트 둘러보기**(`/` · `/about_me/` · `/blog/` · `/blog/1/` · `/blog/99/` · 외부 요청 6곳) → **`{% static %}` · `findstatic` · CSS 를 막으면** → **ListView / DetailView 가 규칙으로 정하는 템플릿 · 변수** · Http404 → **`string_if_invalid` 로 빈 변수 드러내기** → 교재 템플릿 문법 확인 |
| [`django_media_imagefield.ipynb`](./django_media_imagefield.ipynb) | `0003` 마이그레이션(`varchar(100)`) · **Pillow 가 없으면 `fields.E210`** → **관리자에서 이미지 올리기**(디스크 경로 · DB 값 · `.url`) → **`/media/` 404 → `static()` 추가 후 200** · `DEBUG=False` 면 0개 → 같은 이름 파일 · 보충 교재 `get_file_name` / `get_file_ext` |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값 · 화면은 실제 실행 결과 (Django 5.2.20 · Chromium) |

**올리지 않은 것** — `db.sqlite3` (관리자 계정 · 수업 중 쓴 글) · `__pycache__/` · `.vscode/` · 교재 PDF 2개. 수업 파일은 `SECRET_KEY` 한 줄 말고는 받은 그대로(CRLF 포함)이고, 고칠 점은 노트북의 📝 에 적었다.

> 화면 캡처의 회색 '대체 이미지' — 수업 템플릿은 대표 이미지가 없는 글에 `picsum.photos` 의 **무작위 실제 사진**을 넣는다. 사람이 찍힌 사진이 나올 수 있어 노트북 · GIF 에서는 회색 이미지로 바꿔 찍었다. 올린 이미지는 노트북이 그린 그림이다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ python manage.py …` · `--- 제목 ---` | 실행한 명령 · `shell -c` 코드와 그 출력 |
| `<가림>` · `<프로젝트 폴더>` | 비밀 키 · 내 컴퓨터 경로를 감춘 자리 |
| `⟪변수 없음⟫` | `string_if_invalid` 를 켜서 드러난 빈 템플릿 변수 |
| `📝` | 수업 파일 · 교재에서 고칠 점 · 보충 |

두 노트북 모두 실제로 끝까지 실행 · 오류(파이썬) 0 — `fields.E210` · `Http404` · `/media/` 404 는 일부러 낸 결과다.

## 실행 방법
1. Django : `pip install django pillow` → `cd work5` → `python manage.py migrate` → `createsuperuser` → `runserver` → `http://127.0.0.1:8000/` · `/blog/` · `/admin/` (대표 이미지를 화면에 보이려면 프로젝트 `urls.py` 에 `static()` 추가 — 노트북 2 §3)
2. 노트북 : `pip install "Django==5.2.20" pillow playwright` → `python -m playwright install chromium` → 실행 (각 30~40초) — 지난 시간 폴더와 비교하는 칸은 저장소 구조 그대로일 때 동작
3. 정리 환경 : Python 3.13 · Django 5.2.20 · Pillow 13 · `playwright 1.63` (Chromium 158)

## 교재 범위
| 교재 | 쪽 | 오늘 노트 |
|---|---|---|
| `교재14 · 30. Django 프레임워크` (`django교재_v1.pdf`, 32쪽) | p.16~25 템플릿 문법 · p.26~31 Bootstrap · 정적 파일 | 노트북 1 §3 · §6 (p.3~15 프로젝트 · 앱 · MTV · 마이그레이션은 [Day 071](../../2026-12-17/README.md)) |
| `장고django_보충_교재수정.pdf` (수정판 · 12쪽) | p.1 URL 변수 `<int:pk>` · p.2~6 미디어 · `ImageField` · `static()` · p.7~8 `get_file_name` / `get_file_ext` · p.11~12 네비게이션 바 · 푸터 | 노트북 1 §4 · 노트북 2 |
| 아직 | 교재 p.23~24 **템플릿 상속**(수업 코드에 아직 없음) · 보충 p.9~10 Font Awesome · 첨부 파일 다운로드(`file_upload` 필드 아직 없음) | — |

> 보충 교재는 **수정판**(`장고django_보충_교재수정.pdf`) 기준이다. 처음 받은 파일은 p.2 · p.5 · p.6 글자가 커서 줄이 어긋나고 아래가 잘렸었다. 수정판은 글자 크기를 맞췄고, p.4 의 예시 경로를 `work6` 에서 `work5` 로 고쳤다. 내용(코드 · 쪽 번호)은 같다. p.2 · p.6 에는 아직 `work6` 이 남아 있다 (📝 노트북 2 정리 표).

## 결과 요약
| 실습 | 결과 |
|---|---|
| 달라진 파일 | 새 파일 10개 · 고친 파일 6개 · `index.html` → `ori/post_list.html` |
| 주소 | `/` 200 대문 · `/about_me/` 200 · `/blog/` 200 · `/blog/1/` 200 · **`/blog/99/` 404** (`No post found matching the query`) |
| 정적 파일 | `{% static … %}` → `/static/blog/bootstrap/bootstrap.min.css` 200 (v4.5.2) · 막으면 맨 HTML · 📝 JS 는 CDN 4.4.1 · `blog-post.css` 미연결 · 외부 요청 6곳 |
| ListView / DetailView | 템플릿 `blog/post_list.html` · 변수 `post_list` = `object_list` · `ORDER BY id DESC` / `blog/post_detail.html` · `post` = `object` |
| 빈 변수 | 목록 `post.author` (📝 반복 변수는 `p`) · 상세 `post.author` · `post.hook_text` — 나머지 미구현 필드는 `{% if %}` 안이라 그냥 숨음 |
| 교재 확인 | `truncatechars:10` → `안녕하세요 반갑습…` (**`…` 포함 10자**) · `default` 는 0 · '' 도 바꿈 / `default_if_none` 은 None 만 |
| ImageField | `0003` = `varchar(100) NOT NULL` · 기존 글 `''` · Pillow 없으면 `fields.E210` |
| 이미지 올리기 | 디스크 `_media/blog/images/2026/12/21/sample.png` · DB `'blog/images/2026/12/21/sample.png'` · `.url` `/media/blog/images/2026/12/21/sample.png` |
| `/media/` | 수업 `urls.py` 그대로 **404** (깨진 이미지) → `static()` 추가 **200** (800×260 표시) · `DEBUG=False` 면 `static()` 0개 |
| 같은 이름 | `sample_Khpymyn.png` 처럼 무작위 7글자를 붙여 저장 |
