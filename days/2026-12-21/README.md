---
day: 073
date: 2026-12-21
weekday: 월
week: 17
phase: AI 활용 애플리케이션 개발
title: Django 3일차 — 정적 파일 · Bootstrap 템플릿 · ListView / DetailView · URL 변수 <int:pk> · 대문 / 자기소개 페이지 · ImageField · MEDIA_URL / MEDIA_ROOT · static()
tags: django, static-files, staticfiles, bootstrap, bootstrap4, load-static, findstatic, class-based-view, listview, detailview, as-view, url-converter, int-pk, get-absolute-url, http404, single-pages, landing-page, template-inheritance, string-if-invalid, template-filters, truncatechars, default, imagefield, pillow, media-url, media-root, upload-to, django-conf-urls-static, filefield, admin, playwright, chromium
---

# Day 073 · 2026-12-21 (월)

`AI 활용 애플리케이션 개발` · 17주차

> **한 줄 요약** — Django 블로그를 **Bootstrap 4 템플릿**으로 꾸미고, 함수 view 를 **`ListView` · `DetailView`** 로 바꾸고(`/blog/` · `/blog/<int:pk>/`), `single_pages` 앱으로 **대문(`/`) · 자기소개** 페이지를 만들고, 글에 **대표 이미지 `ImageField`** 를 붙였다. 실제로 띄워 보니 다섯 주소는 모두 의도대로 열렸고(`/blog/99/` 는 404), Django 는 클래스 이름만으로 `blog/post_list.html` · 변수 `post_list` 를 정했다. 그런데 관리자에서 이미지를 올리면 파일은 `_media/blog/images/2026/12/21/` 에 잘 저장되지만 **수업 `urls.py` 에 `static()` 한 줄이 없어 `/media/…` 가 404** 였고(보충 교재 p.4 의 코드), 넣자 200 으로 이미지가 보였다. 완성본에서 가져온 템플릿은 아직 없는 필드를 조용히 비워 두는데, `string_if_invalid` 로 드러내니 목록의 `{{ post.author }}` 가 반복 변수 `p` 대신 `post` 를 쓰는 실수도 보였다.

📂 실습 노트북
- [`lecture/django_static_bootstrap_cbv.ipynb`](./lecture/django_static_bootstrap_cbv.ipynb) — 달라진 파일 · 사이트 둘러보기 · 정적 파일과 Bootstrap · ListView / DetailView · 빈 변수 드러내기 · 교재 템플릿 문법 확인
- [`lecture/django_media_imagefield.ipynb`](./lecture/django_media_imagefield.ipynb) — ImageField · Pillow · 관리자 이미지 올리기 · `/media/` 404 → `static()` · 같은 이름 파일 · `get_file_name` / `get_file_ext`

📊 수업 파일 → [`lecture/work5/`](./lecture/work5/) — [`blog/views.py`](./lecture/work5/blog/views.py) · [`blog/urls.py`](./lecture/work5/blog/urls.py) · [`blog/models.py`](./lecture/work5/blog/models.py) · [`post_list.html`](./lecture/work5/blog/templates/blog/post_list.html) · [`post_detail.html`](./lecture/work5/blog/templates/blog/post_detail.html) · [`single_pages/urls.py`](./lecture/work5/single_pages/urls.py) · [`django_project/urls.py`](./lecture/work5/django_project/urls.py) · [`settings.py`](./lecture/work5/django_project/settings.py) 외 33개 (받은 그대로 · `SECRET_KEY` 값만 `****` · `db.sqlite3` 제외)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값 · 화면은 실제 실행 결과 · 무작위 사진은 회색 대체 이미지)
📖 교재 → `교재14 · 30. Django 프레임워크` (`django교재_v1.pdf`) **p.16~31** (템플릿 문법 · Bootstrap · 정적 파일) + `장고django_보충_교재수정.pdf` (수정판) **p.1~8 · p.11~12** (URL 변수 · 미디어 · ImageField · `static()` · 파일 이름 / 확장자 · 네비게이션 바). 남은 범위 : 교재 p.23~24 템플릿 상속 · 보충 p.9~10 첨부 파일 다운로드 (수업 코드에 아직 없음)
⚙️ **설치 · 실행** — `pip install django pillow` → 받은 폴더에서 `migrate` → `createsuperuser` → `runserver` → `/` · `/blog/` · `/admin/`. 노트북은 `pip install "Django==5.2.20" pillow playwright` → `python -m playwright install chromium` (수업 폴더는 건드리지 않고 임시 복사본에서 실험)

> **출력 표시** — `$ python …` 명령과 출력 · `⟪변수 없음⟫` 드러낸 빈 변수 · `📝` 고칠 점 · 보충

---

## 1. 사이트 구조 — 대문 · 자기소개 · 블로그

```python
# django_project/urls.py
urlpatterns = [path('blog/', include('blog.urls')), path('admin/', admin.site.urls), path('', include('single_pages.urls'))]
# single_pages/urls.py                         # blog/urls.py
path('about_me/', views.about_me),             path('', views.PostList.as_view()),
path('', views.landing),                       path('<int:pk>/', views.PostDetail.as_view()),
```

![사이트 둘러보기](./lecture/images/anim_05_site_pages.gif)

🎬 `/` · `/about_me/` · `/blog/` · `/blog/1/` · `/blog/99/` 를 차례로 연 실제 화면. 대문 · 자기소개는 아직 뼈대 HTML, 블로그는 Bootstrap 4 카드 · 네비게이션 바 · 사이드바. 없는 글은 404.

- `/` 가 이제 대문이다 (지난 시간에는 404). 블로그 화면은 Font Awesome · jQuery · Popper · Bootstrap JS · picsum 등 **외부 주소 6곳**에서 파일을 받는다 — 인터넷이 없으면 아이콘 · 드롭다운 · 사진이 빠진다.
- 📝 대문 · 자기소개의 `<nav>`, 블로그 두 템플릿의 네비게이션 바가 파일마다 복사되어 있다 → 교재 p.23~24 **템플릿 상속**(`base.html` + `{% block %}` / `{% extends %}`).

## 2. 정적 파일과 Bootstrap (교재 p.26~31)

![정적 파일과 Bootstrap](./lecture/images/anim_01_static_bootstrap.gif)

🎬 `{% load static %}` · `{% static 'blog/bootstrap/bootstrap.min.css' %}` → `/static/blog/bootstrap/bootstrap.min.css` (`STATIC_URL` 을 앞에) → 개발 서버가 `blog/static/blog/bootstrap/` 에서 찾아 200 (`findstatic` 으로 확인) → 같은 페이지를 CSS 를 막았을 때와 받았을 때.

- `앱/static/앱이름/…` 구조 : 모든 앱의 static 파일이 `/static/` 한 곳에 모이므로 앱 이름 폴더로 구분한다 (교재 p.29). 배포 때는 `STATIC_ROOT` + `collectstatic`.
- 📝 CSS 는 Bootstrap **4.5.2**, 템플릿 끝 JS 는 CDN **4.4.1** · 함께 넣은 `blog-post.css` 는 어느 템플릿에도 연결되지 않았다.
- 📝 교재 p.30 `STATIC_URL = 'static/’` 둥근 닫는 따옴표(복사하면 SyntaxError) · p.31 '압축 해재' → '해제'.

## 3. 클래스 view — `ListView` · `DetailView`

![클래스 view 흐름](./lecture/images/anim_02_cbv_flow.gif)

🎬 `/blog/` → `PostList.as_view()` → `ordering='-pk'`(`ORDER BY id DESC`) → 규칙으로 정한 `blog/post_list.html` · `post_list` / `/blog/2/` → `<int:pk>` 로 `pk=2` → `PostDetail` → `blog/post_detail.html` · `post`. 값은 view 객체에 직접 물어본 결과.

| | `ListView` | `DetailView` |
|---|---|---|
| 템플릿 | `앱/모델_list.html` → `blog/post_list.html` | `blog/post_detail.html` |
| 변수 | `post_list` (= `object_list`) | `post` (= `object`) |
| 없을 때 | 빈 목록 (`{% if post_list.exists %}` → '아직 게시물이 없습니다.') | **Http404** `No post found matching the query` |

- `<int:pk>` : URL 의 숫자를 정수로 바꿔 `pk` 이름으로 넘김 (보충 교재 p.1) · `/blog/abc/` 는 패턴에 맞지 않아 404.
- 📝 `get_absolute_url()` 이 `f'/blog/{self.pk}/'` 로 주소를 직접 만든다 → URL `name=` + `reverse()` · `{% url %}` (교재 p.21).

## 4. 템플릿이 조용히 비우는 변수

![빈 변수 드러내기](./lecture/images/anim_03_invalid_vars.gif)

🎬 평소의 `/blog/2/` → 복사본 `settings.py` 에 `'string_if_invalid': '⟪%s 없음⟫'` 을 켠 `/blog/2/` · `/blog/`. 드러난 것은 상세 `post.hook_text` · `post.author`, 목록 `post.author`.

- 수업 템플릿은 완성된 블로그(Do It Django)의 것이라 아직 없는 필드(`hook_text` · `author` · `category` · `tags` · `file_upload` · 댓글)를 쓴다. Django 템플릿은 없는 변수를 **에러 없이 빈칸**으로 두고, `{% if %}` 안에서는 그냥 거짓이 된다.
- 📝 목록의 `{{ post.author | upper }}` → 반복 변수 `p` 를 써야 한다 (`{{ p.author | upper }}`).

## 5. 대표 이미지 `ImageField` · 미디어 파일 (보충 교재 p.2~8)

```python
head_image = models.ImageField(upload_to='blog/images/%Y/%m/%d/', blank=True)   # Pillow 필요
MEDIA_URL = '/media/'                                                           # settings.py
MEDIA_ROOT = os.path.join(BASE_DIR, '_media')
```

![미디어 파일 흐름](./lecture/images/anim_04_media_flow.gif)

🎬 관리자에서 이미지를 올리면 ① 파일은 `_media/blog/images/2026/12/21/sample.png` ② DB 에는 경로 문자열 `'blog/images/2026/12/21/sample.png'`(`varchar(100)`) ③ 템플릿 `{{ p.head_image.url }}` → `/media/blog/images/2026/12/21/sample.png` ④ 수업 `urls.py` 그대로는 **404** (깨진 이미지 + `alt` 글자) ⑤ `static()` 을 넣자 **200** 으로 그림이 보인다.

```python
from django.conf import settings
from django.conf.urls.static import static
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)   # 📝 수업 urls.py 에 빠짐
```

- `static()` 은 **`DEBUG=True` 에서만** URL 을 만든다(`DEBUG=False` 면 0개) — 배포에서는 웹 서버 · 클라우드 저장소가 미디어 파일을 보낸다.
- Pillow 가 없으면 `check` 가 `fields.E210 Cannot use ImageField because Pillow is not installed` 로 멈춘다 (교재 p.3 `pip install django pillow …`).
- 같은 이름을 또 올리면 `sample_xxxxxxx.png` 처럼 무작위 7글자를 붙여 저장한다 (덮어쓰지 않음).
- 📝 보충 p.5 의 `<img src="{{ p.head_image.url }}">` 한 줄만 쓰면 이미지 없는 글에서 `ValueError: The 'head_image' attribute has no file associated with it.` → p.6 처럼 `{% if p.head_image %}` … `{% endif %}` 로 감싼다 (수업 템플릿은 이미 감싸 둠).
- 📝 보충 예시 경로 p.2 · p.6 `work6/_media/…` → 수업 폴더 `work5/_media/…` (수정판 p.4 는 `work5` 로 고쳐짐).
- 📝 보충 p.8 `split('.')[-1]` 은 `Report.PDF` → `'PDF'` 라 템플릿의 `== 'pdf'` 와 어긋남 → `.lower()` · 보충 p.10 `Download<a>` → `</a>`.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| 정적 파일 | `앱/static/앱이름/…` · `{% load static %}` + `{% static '…' %}` · 개발 서버는 자동, 배포는 `collectstatic` |
| Bootstrap | 클래스 이름(`card` · `btn btn-primary` · `navbar`)만 붙이면 디자인 · CSS 와 JS 버전 맞추기 |
| 클래스 view | `ListView` → `모델_list.html` · `모델_list` / `DetailView` → `모델_detail.html` · `모델` · `.as_view()` |
| URL 변수 | `<int:pk>` → 정수 변환 + 키워드 인자 · 주소에는 `name=` 을 붙여 `reverse()` / `{% url %}` |
| 템플릿 | 없는 변수는 조용히 빈칸 → `string_if_invalid` 로 디버깅 · 공통 레이아웃은 상속 |
| 미디어 | `ImageField`(Pillow) · DB 에는 경로 문자열 · `MEDIA_ROOT` 에 파일 · 개발 서버는 `static()` 을 직접 연결 |

## 🔁 복습

**수업 파일 · 교재에서 고칠 점 (📝)**
- [x] 프로젝트 `urls.py` : `static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)` 누락 → 올린 이미지 404
- [x] `post_list.html` : `{{ post.author | upper }}` → `{{ p.author | upper }}`
- [x] 템플릿 : Bootstrap CSS 4.5.2 ↔ JS 4.4.1 · `blog-post.css` 미연결 · 외부 CDN 의존
- [x] `models.py` : `get_absolute_url` 주소 직접 작성 → `reverse()`
- [x] `landing.html` · `about_me.html` · 블로그 템플릿 : 네비게이션 바 복사 → 템플릿 상속
- [x] `single_pages/urls.py` 주석 : `'http:127.0.0.1:8000/'` → `'http://127.0.0.1:8000/'`
- [x] 교재 p.3 : `conda create –n` (긴 대시) → `-n`
- [x] 교재 p.12 : `select * from Post` → 실제 테이블 `blog_post`
- [x] 교재 p.18 : `truncatechars:10` 은 `…` 포함 10글자
- [x] 교재 p.30 · 31 : `'static/’` 따옴표 · '압축 해재'
- [x] 보충 p.4 : `static()` 은 import 2줄 함께 · `DEBUG=True` 전용
- [x] 보충 p.5 · 6 : `head_image.url` 은 `{% if p.head_image %}` 안에서 (없으면 `ValueError`) · 예시 경로 `work6` → `work5`
- [x] 보충 p.8 · 10 : 확장자 대소문자 · `Download<a>` → `</a>`

**직접 해본 것**
- 지난 시간 폴더와 `ast` 비교 · 다섯 주소 접속 · 외부 요청 수집 · CSS 를 막고 다시 열기 · `findstatic`
- `RequestFactory` 로 ListView / DetailView 의 템플릿 이름 · 변수 · SQL · Http404 확인
- `string_if_invalid` 로 빈 변수 드러내기 · 교재 필터(`truncatechars` · `default` · `default_if_none`) · 주석 실행
- `sqlmigrate blog 0003` · Pillow 를 숨기고 `check` · 관리자에서 이미지 올리기 · `/media/` 404 → `static()` → 200 · `DEBUG=False` 의 `static()` · 같은 이름 저장

**막혔던 부분 / 질문**
- [ ] `base.html` 하나에 네비게이션 바 · 푸터를 두고 `post_list` · `post_detail` · `landing` · `about_me` 가 `{% extends %}` 하도록 바꾸면 Bootstrap 은 어디에 `{% load static %}` 해야 할까?
- [ ] 첨부 파일 `file_upload = models.FileField(upload_to='blog/files/%Y/%m/%d/', blank=True)` 과 보충 p.7~10 의 `get_file_name` · `get_file_ext` · 다운로드 버튼은 다음 시간?
- [ ] `hook_text` · `author`(ForeignKey) · `category` · `tags` 를 차례로 추가하면 템플릿의 빈칸이 하나씩 채워질까?
- [ ] 글을 지우면 `_media` 의 이미지 파일도 지워야 할까? (Django 는 자동으로 지우지 않음)

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Django 문서 — [정적 파일 관리](https://docs.djangoproject.com/en/5.2/howto/static-files/) · [`static` 템플릿 태그](https://docs.djangoproject.com/en/5.2/ref/templates/builtins/#static) · [`ListView`](https://docs.djangoproject.com/en/5.2/ref/class-based-views/generic-display/#listview) · [`DetailView`](https://docs.djangoproject.com/en/5.2/ref/class-based-views/generic-display/#detailview) · [URL 변환기 (path converters)](https://docs.djangoproject.com/en/5.2/topics/http/urls/#path-converters)
- Django 문서 — [`ImageField`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#imagefield) · [`MEDIA_ROOT`](https://docs.djangoproject.com/en/5.2/ref/settings/#media-root) · [개발 중 사용자 업로드 파일 제공 (`static()`)](https://docs.djangoproject.com/en/5.2/howto/static-files/#serving-files-uploaded-by-a-user-during-development) · [`string_if_invalid`](https://docs.djangoproject.com/en/5.2/ref/templates/api/#how-invalid-variables-are-handled) · [템플릿 상속](https://docs.djangoproject.com/en/5.2/ref/templates/language/#template-inheritance)
- Bootstrap — [Bootstrap 4.5 문서](https://getbootstrap.com/docs/4.5/getting-started/introduction/) · [Start Bootstrap Blog Post 템플릿](https://startbootstrap.com/template/blog-post)
- 도구 — [Pillow](https://pillow.readthedocs.io/) · [Playwright for Python](https://playwright.dev/python/)
