# 2026-12-22 수업 실습 — Django 4일차 : 템플릿 상속(`base.html` · `include`) · 테스트(`tests.py` · BeautifulSoup) · 첨부 파일 `FileField` · 다운로드 버튼

| 파일 | 내용 |
|---|---|
| [`work5/`](./work5/) | 수업 Django 프로젝트 원본 — [Day 073](../../2026-12-21/lecture/work5/) 에 이어서 **템플릿 상속**(`base.html` · `navbar.html` · `footer.html` + `post_list.html` · `post_detail.html`) · **`tests.py`** · **`file_upload`**(`0004`) · 프로젝트 `urls.py` 의 `static()` (36개 파일) |
| `work5/django_project/settings.py` | 📝 `SECRET_KEY` 값만 `'django-insecure-****'` 로 가렸다 (나머지는 받은 그대로) |
| `work5/blog/templates/blog/` | 상속 템플릿 5개 — 채팅으로 함께 받은 `base.html` · `navbar.html` · `footer.html` · `post_list.html` · `post_detail.html` 과 **같은 파일**(내용 비교로 확인). 어제의 `ori/post_list.html` 은 수업 폴더에서 빠졌다 |
| [`django_template_inheritance_tests.ipynb`](./django_template_inheritance_tests.ipynb) | 지난 시간과 달라진 파일 → **`manage.py test`**(테스트 DB · FAIL 과 ERROR 비교) → **상속 구조**(줄 수 · 거친 템플릿 4개) · `extends` 규칙 실험 → **어제 vs 오늘 화면 비교** → 빈 변수 드러내기 → **테스트를 더 써 보기**(대문 · 자기소개 FAIL → 상속으로 고쳐 OK) |
| [`django_file_upload_download.ipynb`](./django_file_upload_download.ipynb) | `0004` 마이그레이션 → **관리자에서 파일 첨부**(저장 이름 · `.url`) → **`get_file_name` / `get_file_ext` 가 없을 때와 넣은 뒤** 다운로드 버튼 → `download` 속성 · 응답 헤더 → **글을 지워도 남는 파일** → **아무 파일이나 올라감 · `FileExtensionValidator`** |
| [`AI와_보안.pdf`](./AI와_보안.pdf) · [`토큰_경제.pdf`](./토큰_경제.pdf) | 수업 글 3번 'ai와 보안 문제' · 4번 '토큰 경제' 에 첨부한 한 단락짜리 설명 PDF (각 1쪽 · 받은 그대로 — 수업 `_media/blog/files/2026/12/22/` 의 파일과 같음) |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값 · 화면은 실제 실행 결과 (Django 5.2.20 · Chromium) |

**올리지 않은 것** — `db.sqlite3` (관리자 계정 · 수업 중 쓴 글 4개) · `_media/` 의 대표 이미지 4개 (하나에 사람 사진이 있음) · `__pycache__/` · `.vscode/` · 교재 PDF. 수업 파일은 `SECRET_KEY` 한 줄 말고는 받은 그대로(CRLF 포함)이고, 고칠 점은 노트북의 📝 에 적었다.

> 화면 캡처의 회색 '대체 이미지' — 수업 템플릿은 대표 이미지가 없는 글에 `picsum.photos` 의 **무작위 실제 사진**을 넣는다. 사람이 찍힌 사진이 나올 수 있어 노트북 · GIF 에서는 회색 이미지로 바꿔 찍었다. 올린 첨부 파일은 모두 노트북이 만든 것이다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ python manage.py …` · `--- 제목 ---` | 실행한 명령 · `shell -c` 코드와 그 출력 |
| `<가림>` · `<프로젝트 폴더>` · `<site-packages>/` | 비밀 키 · 내 컴퓨터 경로를 감춘 자리 |
| `FAIL:` / `ERROR:` | 테스트 실패 — 비교가 틀림 / 테스트 코드가 예외로 멈춤 |
| `⟪변수 없음⟫` | `string_if_invalid` 를 켜서 드러난 빈 템플릿 변수 |
| `📝` | 수업 파일 · 교재에서 고칠 점 · 보충 |

두 노트북 모두 실제로 끝까지 실행 · 오류(파이썬) 0 — 테스트 FAIL · ERROR, `TemplateDoesNotExist` · `TemplateSyntaxError`, 확장자 오류는 일부러 낸 결과다.

## 실행 방법
1. Django : `pip install django pillow beautifulsoup4` (교재 p.3) → `cd work5` → `python manage.py migrate` → `python manage.py test` (테스트 1개 OK) → `createsuperuser` → `runserver` → `/blog/` · `/admin/`
2. 노트북 : `pip install "Django==5.2.20" pillow beautifulsoup4 playwright` → `python -m playwright install chromium` → 실행 (각 약 40초) — 노트북 1의 '지난 시간과 비교' · '화면 비교' 는 저장소 구조 그대로(`../../2026-12-21/lecture/work5/`)일 때 동작
3. 정리 환경 : Python 3.13 · Django 5.2.20 · beautifulsoup4 4.15 · `playwright 1.63` (Chromium 158)

## 교재 범위
| 교재 | 쪽 | 오늘 노트 |
|---|---|---|
| `교재14 · 30. Django 프레임워크` (`django교재_v1.pdf`, 32쪽) | **p.23~24 템플릿 상속** · p.3 `beautifulsoup4` · p.7 `manage.py test` · p.10 `tests.py` | 노트북 1 §2 · §3 · §6 |
| `장고django_보충_교재수정.pdf` (12쪽) | **p.7~8** `get_file_name` / `get_file_ext` · **p.9** Font Awesome · **p.10** 다운로드 버튼 · p.11~12 네비게이션 바 · 푸터(`navbar.html` · `footer.html`) | 노트북 2 §3 · §4 · 노트북 1 §3 |
| 남은 범위 | 없음 — 교재 v1 p.3~31 · 보충 p.1~12 가 Day 071~074 수업 내용에 모두 들어갔다 | — |

## 결과 요약
| 실습 | 결과 |
|---|---|
| 달라진 파일 | 새 파일 4개(`0004` · `base` · `navbar` · `footer`) · 템플릿 `post_list` 222 → **59줄** · `post_detail` 315 → **158줄** · `ori/post_list.html` 삭제 · `urls.py` 에 `static()` ✅ |
| 수업 테스트 | `Ran 1 test` **OK** (테스트 DB 는 메모리 · 수업 DB 그대로) · 안내 문구를 바꾸면 **FAIL** (`AssertionError`) · `<nav>` 를 없애면 **ERROR** (`AttributeError`) |
| 템플릿 상속 | `/blog/` = `post_list` → `base` → `navbar` · `footer` **4개** · 두 페이지 537줄 → 217줄 + 공통 169줄 · `<nav>` 는 `navbar.html` 한 곳 |
| `extends` 규칙 | 교재 p.24 `'base.html'` → `TemplateDoesNotExist` · `{% load %}` 이 앞서면 `TemplateSyntaxError` · 앞의 글자는 결과 맨 앞에 남음 · `{{ block.super }}` → `'글 목록 \| Blog'` |
| 화면 비교 | 어제 템플릿 vs 상속 템플릿 — `/blog/` · `/blog/3/` 의 제목 · 네비게이션 바 · 본문 · 푸터 글자 **모두 같음** |
| 빈 변수 | 목록 `p.get_file_name` · `post.author` / 상세 `post.author` · `post.hook_text` (+ 첨부 있는 글 `post.get_file_name`) |
| 테스트 더 쓰기 | 대문 · 자기소개 'Do It Django' 네비게이션 바 테스트 **FAIL(3개 중 1)** → 두 템플릿을 `blog/base.html` 상속으로 → **OK(3개)** |
| 첨부 파일 | `'보고서 2026.csv'` → 저장 `보고서_2026.csv` · `.url` `/media/…/%EB%B3%B4…_2026.csv` · `varchar(100)` |
| 다운로드 버튼 | 메서드 없음 → `Download:` (이름 빈칸 · `far fa-file`) / 보충 p.7~8 추가 → `Download: 보고서_2026.csv` · `fas fa-file-csv` · `Report.PDF` → `'PDF'` · `README` → `'README'` |
| 응답 · 내려받기 | `text/csv` · `application/pdf` · `Content-Disposition: inline` → `download` 속성으로 `보고서_2026.csv` 저장 |
| 지우기 | 글 삭제 → 파일 **남음** · `file_upload.delete()` → 지워짐 |
| 확장자 | `hello.html` 첨부 → `text/html` 로 열려 스크립트 실행 · `FileExtensionValidator` → `File extension “html” is not allowed` · `makemigrations` → `0005_alter_post_file_upload` |
