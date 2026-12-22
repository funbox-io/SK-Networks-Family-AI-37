---
day: 074
date: 2026-12-22
weekday: 화
week: 17
phase: AI 활용 애플리케이션 개발
title: Django 4일차 — 템플릿 상속 (base.html · block · extends · include) · 테스트 (tests.py · TestCase · Client · BeautifulSoup) · 첨부 파일 FileField · get_file_name / get_file_ext · 다운로드 버튼
tags: django, template-inheritance, base-html, block, extends, include, block-super, navbar, footer, bootstrap4, font-awesome, testing, tdd, testcase, test-client, manage-py-test, beautifulsoup4, bs4, assertin, string-if-invalid, filefield, upload-to, get-valid-filename, media-url, media-root, django-conf-urls-static, content-disposition, download-attribute, fileextensionvalidator, file-upload-security, orphan-files, admin, playwright, chromium
---

# Day 074 · 2026-12-22 (화)

`AI 활용 애플리케이션 개발` · 17주차

> **한 줄 요약** — 블로그 템플릿을 **템플릿 상속**으로 바꿔 `<head>` · 네비게이션 바 · 사이드바 · 푸터를 `base.html` · `navbar.html` · `footer.html` 에 모았고(두 페이지 537줄 → 217줄 + 공통 169줄), **`tests.py`** 로 목록 페이지를 자동 검사했다(`Ran 1 test … OK`). 어제 템플릿과 화면 글자를 비교하니 제목 · 네비게이션 바 · 본문 · 푸터가 모두 같았다. 글에 **첨부 파일 `FileField`** 를 붙여 관리자에서 `'보고서 2026.csv'` 를 올리니 `보고서_2026.csv` 로 저장됐는데, 템플릿이 부르는 **`get_file_name` · `get_file_ext` 가 모델에 없어** 다운로드 버튼이 `Download:` 뿐이었다 — 보충 교재 p.7~8 의 두 메서드를 넣자 파일 이름과 CSV 아이콘이 나왔다. 어제 📝 로 적은 `static()` 은 오늘 수업 `urls.py` 에 들어가 해결됐다.

📂 실습 노트북
- [`lecture/django_template_inheritance_tests.ipynb`](./lecture/django_template_inheritance_tests.ipynb) — 달라진 파일 · `manage.py test`(FAIL / ERROR) · 상속 구조 · `extends` 규칙 · 어제 vs 오늘 화면 · 빈 변수 · 테스트를 더 써 보기(TDD)
- [`lecture/django_file_upload_download.ipynb`](./lecture/django_file_upload_download.ipynb) — `FileField` · 관리자 첨부 · 다운로드 버튼(메서드 전 / 후) · `download` 속성과 응답 헤더 · 남는 파일 · `FileExtensionValidator`

📊 수업 파일 → [`lecture/work5/`](./lecture/work5/) — [`base.html`](./lecture/work5/blog/templates/blog/base.html) · [`navbar.html`](./lecture/work5/blog/templates/blog/navbar.html) · [`footer.html`](./lecture/work5/blog/templates/blog/footer.html) · [`post_list.html`](./lecture/work5/blog/templates/blog/post_list.html) · [`post_detail.html`](./lecture/work5/blog/templates/blog/post_detail.html) · [`blog/tests.py`](./lecture/work5/blog/tests.py) · [`blog/models.py`](./lecture/work5/blog/models.py) · [`django_project/urls.py`](./lecture/work5/django_project/urls.py) 등 36개 (받은 그대로 · `SECRET_KEY` 값만 `****` · `db.sqlite3` · `_media` 제외) + 첨부 PDF 2개
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값 · 화면은 실제 실행 결과 · 무작위 사진은 회색 대체 이미지)
📖 교재 → `교재14 · 30. Django 프레임워크` (`django교재_v1.pdf`) **p.23~24** 템플릿 상속 · p.3 · 7 · 10 테스트 + `장고django_보충_교재수정.pdf` **p.7~12** (파일 이름 / 확장자 · Font Awesome · 다운로드 버튼 · 네비게이션 바 · 푸터). 교재 · 보충의 남은 범위 없음
⚙️ **설치 · 실행** — `pip install django pillow beautifulsoup4` → 받은 폴더에서 `migrate` → **`python manage.py test`** → `createsuperuser` → `runserver` → `/blog/` · `/admin/`. 노트북은 `pip install "Django==5.2.20" pillow beautifulsoup4 playwright` → `python -m playwright install chromium` (수업 폴더는 건드리지 않고 임시 복사본에서 실험)

> **출력 표시** — `$ python …` 명령과 출력 · `FAIL:` / `ERROR:` 테스트 실패 · `⟪변수 없음⟫` 드러낸 빈 변수 · `📝` 고칠 점 · 보충

---

## 1. 템플릿 상속 — `base.html` 하나에 공통 부분 (교재 p.23~24)

```django
{# blog/base.html (부모 · 요약) #}                    {# blog/post_list.html (자식 · 요약) #}
{% load static %}                                     {% extends 'blog/base.html' %}
<title>{% block head_title %}Blog{% endblock %}</title>
{% include 'blog/navbar.html' %}                      {% block main_area %}
<div id="main-area">{% block main_area %}{% endblock %}</div>     <h1>Blog</h1> … 카드 목록 …
{% include 'blog/footer.html' %}                      {% endblock %}
```

![템플릿 상속](./lecture/images/anim_01_template_inheritance.gif)

🎬 자식 `post_list.html`(59줄)이 채우는 `main_area`(주황) → 부모 `base.html`(90줄)의 사이드바 · CSS · JS(파랑) → `{% include %}` 로 끼우는 `navbar.html`(71줄) · `footer.html`(8줄) → 한 페이지. `/blog/` 응답은 실제로 **4개 템플릿**을 거쳤다.

| | 어제 (상속 전) | 오늘 (상속) |
|---|---|---|
| `post_list.html` · `post_detail.html` | 222줄 · 315줄 (각자 `<head>` · `<nav>` · 사이드바 · 푸터) | **59줄 · 158줄** (`main_area` · `head_title` 블록만) |
| 공통 부분 | 두 파일에 복사 | `base.html` 90 · `navbar.html` 71 · `footer.html` 8줄 |
| 화면 | | 제목 · 네비게이션 바 · 본문 · 푸터 글자 **모두 같음** (`/blog/` · `/blog/3/`) |

- 📝 교재 p.24 예시 `{% extends 'base.html' %}` 는 `base.html` 이 `templates/` 바로 아래일 때의 이름 — 수업처럼 `blog/templates/blog/` 에 두면 **`'blog/base.html'`** 이어야 하고, 그대로 쓰면 `TemplateDoesNotExist`.
- 교재 p.23 '가장 최상단' — 정확히는 **첫 번째 템플릿 태그**. `{% load static %}` 이 앞서면 `TemplateSyntaxError`, 앞에 쓴 글자는 결과 맨 앞(`<!DOCTYPE html>` 앞)에 그대로 남는다. `{{ block.super }}` 로 부모 블록 내용에 덧붙일 수 있다 (`'글 목록 | Blog'`).
- 📝 `base.html` 에 `<meta charset>` · `<meta name="viewport">` 가 없다(휴대폰에서 Bootstrap 반응형이 안 됨) · CSS 4.5.2 ↔ JS 4.4.1 차이도 `base.html` 한 곳으로 옮겨 왔다.

## 2. 테스트 — `tests.py` · `python manage.py test` (교재 p.7 · p.10)

```python
class TestView(TestCase):
    def test_post_list(self):
        response = self.client.get('/blog/')                       # 가짜 브라우저
        soup = BeautifulSoup(response.content, 'html.parser')      # pip install beautifulsoup4 (교재 p.3)
        self.assertEqual(soup.title.text, 'Blog')
        self.assertIn('About Me', soup.nav.text)
        self.assertIn('아직 게시물이 없습니다.', soup.find('div', id='main-area').text)
        # 글 2개를 만든 뒤 다시 열어 두 제목이 보이는지 …
```

![테스트 흐름](./lecture/images/anim_02_test_flow.gif)

🎬 테스트 DB(메모리) 만들기 → `/blog/` 열기 → 제목 `'Blog'` · 네비게이션 바 · 빈 목록 안내 확인 → 글 2개 → `Ran 1 test … OK`. 이어서 안내 문구를 바꾸면 **FAIL**(`AssertionError`), `navbar.html` 의 `<nav>` 를 `<div>` 로 바꾸면 **ERROR**(`AttributeError: 'NoneType' …`).

- 테스트는 **따로 만든 DB** 에서 돌고 끝나면 지워진다 — 수업 DB 의 글 · 관리자 계정은 그대로이고, `migrate` 안 한 복사본에서도 돈다.
- FAIL 은 '기대한 값과 다르다', ERROR 는 '테스트 코드가 예외로 멈췄다'. 📝 1.4 '내비게이션 바가 있다' 는 확인 코드가 없어 `<nav>` 가 없으면 ERROR — `self.assertIsNotNone(navbar)` 를 넣으면 FAIL 로 깔끔하게 잡힌다.
- 수업 테스트는 상속 전 템플릿 · 상속 템플릿 **둘 다 OK** — 테스트가 있으면 이런 구조 변경을 안심하고 할 수 있다.

![TDD 빨강 → 초록](./lecture/images/anim_05_tdd_red_green.gif)

🎬 직접 해 본 것 — 복사본에 `blog/test_extra.py`(상세 페이지 · 대문 · 자기소개의 네비게이션 바 테스트)를 먼저 쓰고 돌리면 **FAIL**(대문 `/` 의 `<nav>` 는 `Blog About me` 뿐) → 대문 · 자기소개를 `{% extends 'blog/base.html' %}` 로 바꾸면 **3개 모두 OK**. '테스트 먼저 → 실패 확인 → 코드 고치기' = 테스트 주도 개발(TDD).

## 3. 첨부 파일 `FileField` (보충 교재 p.7)

```python
file_upload = models.FileField(upload_to='blog/files/%Y/%m/%d/', blank=True)   # 0004 · varchar(100)
```

![첨부 파일 흐름](./lecture/images/anim_03_file_upload_flow.gif)

🎬 관리자 File upload 칸에 `'보고서 2026.csv'` → 이름 정리(공백 → `_`) → `_media/blog/files/2026/12/22/보고서_2026.csv` → DB 에는 경로 문자열 → `.url` 은 한글을 퍼센트 인코딩한 `/media/…/%EB%B3%B4…_2026.csv` → `static()` 이 `200 · text/csv · inline` 으로 돌려준다.

- `ImageField` 와 달리 Pillow 로 '이미지인지' 확인하지 않는다 — **어떤 파일이든 올라간다**. 저장 이름은 `get_valid_filename` 이 공백을 `_` 로 바꾸고 문자 · 숫자 · `-` · `_` · `.` 밖의 글자를 지운다(한글은 남음).
- 수업 글 4개 중 2개에 첨부된 한 단락짜리 설명 PDF → [`lecture/AI와_보안.pdf`](./lecture/AI와_보안.pdf) · [`lecture/토큰_경제.pdf`](./lecture/토큰_경제.pdf) (받은 그대로 함께 올림). 대표 이미지 4개는 사람 사진이 있어 올리지 않았다.

## 4. 다운로드 버튼 — `get_file_name` · `get_file_ext` (보충 교재 p.7~10)

```python
import os
def get_file_name(self):  return os.path.basename(self.file_upload.name)      # 보충 p.7
def get_file_ext(self):   return self.get_file_name().split('.')[-1]           # 보충 p.8
```

![다운로드 버튼](./lecture/images/anim_04_download_button.gif)

🎬 수업 `models.py` 그대로면 버튼이 **`Download:`** 뿐(이름 빈칸 · 아이콘은 늘 `far fa-file`) → 두 메서드를 넣으면 `Download: 보고서_2026.csv` + `fas fa-file-csv` → `Report.PDF` 는 확장자 `'PDF'`(대문자) · `README` 는 `split('.')[-1]` 이 이름 전체를 돌려준다. 실제 화면 캡처.

- 📝 **오늘 템플릿은 `p.get_file_name` · `p.get_file_ext` 를 부르는데 `Post` 모델에 메서드가 없다** — 템플릿은 에러 없이 빈칸으로 두므로 `string_if_invalid` 로 드러내야 보인다.
- 📝 확장자는 `os.path.splitext(name)[1].lstrip('.').lower()` 로 — `'Report.PDF'` → `'pdf'`, `'README'` → `''`. 상세 템플릿에는 `pdf` 갈래가 없고, 목록 템플릿은 갈래마다 같은 아이콘(`far fa-file`)이다.
- `download` 속성 : 개발 서버는 `Content-Disposition: inline`(한글 이름은 `filename*=utf-8''…`)을 보내므로 속성이 없으면 PDF 는 탭에서 열리고, 있으면 `보고서_2026.csv` 로 저장된다. **같은 출처의 파일에만** 통한다 — 다른 주소에 둘 때는 서버가 `attachment` 를 보내야 한다.
- 보충 p.9 Font Awesome 예시는 v6 문법(`fa-regular fa-file`), 템플릿은 v5 문법(`far fa-file`) — 수업 키트는 둘 다 그린다. 📝 보충 p.10 `Download<a>` → `</a>` (수업 템플릿은 바름).

## 5. 첨부 파일을 다룰 때 주의할 점

- **글을 지워도 `_media/` 의 파일은 남는다** (다른 파일로 바꿔 올려도 예전 파일이 남음). `post.file_upload.delete()` 를 먼저 부르거나 `django-cleanup` 을 쓴다 — 어제 질문의 답. 수업 폴더의 `ai_image4.jpg` 도 어느 글도 가리키지 않는 파일이다.
- **아무 파일이나 올라간다** — `hello.html` 을 첨부하니 `/media/…` 에서 `text/html` 로 열려 **스크립트가 실행됐다**(같은 출처). 📝 `validators=[FileExtensionValidator(['csv', 'pdf', 'xlsx', 'xls', 'docx', 'doc', 'txt'])]` 를 붙이자 관리자가 `File extension “html” is not allowed` 로 막았다 (`makemigrations` → `0005_alter_post_file_upload`).

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| 템플릿 상속 | 부모 `{% block 이름 %}` · 자식 맨 처음 `{% extends 'blog/base.html' %}` · 조각은 `{% include %}` · 덧붙이기는 `{{ block.super }}` |
| 테스트 | `TestCase` · `self.client.get()` · BeautifulSoup 으로 HTML 검사 · `python manage.py test` · 테스트 DB 는 따로 · FAIL(값이 다름) vs ERROR(코드가 멈춤) |
| TDD | 원하는 결과를 테스트로 먼저 → 실패 확인 → 고쳐서 통과 |
| `FileField` | DB 에는 경로 문자열 · 파일은 `MEDIA_ROOT` · 이름은 공백 → `_` · 아무 파일이나 받으니 확장자 제한 |
| 다운로드 버튼 | 템플릿이 부르는 메서드는 모델에 · 확장자는 `splitext` + `lower()` · `download` 속성은 같은 출처에서만 |
| 남는 파일 | 글 삭제 ≠ 파일 삭제 → `file_upload.delete()` · `django-cleanup` |

## 🔁 복습

**수업 파일 · 교재에서 고칠 점 (📝)**
- [x] 프로젝트 `urls.py` : `static()` 추가 — 어제 📝 해결 ✅
- [x] `blog/models.py` : 템플릿이 부르는 `get_file_name` · `get_file_ext` 없음 → 보충 p.7~8 메서드 추가
- [x] 보충 p.8 · 템플릿 : `split('.')[-1]` · `== 'pdf'` → `splitext` + `lower()` (대문자 · 확장자 없는 파일)
- [x] `blog/tests.py` 1.4 : `navbar = soup.nav` 확인 없음 → `self.assertIsNotNone(navbar)`
- [x] 교재 p.24 : `{% extends 'base.html' %}` → 앱 폴더에 두면 `'blog/base.html'`
- [x] 교재 p.23 : '가장 최상단' → 첫 번째 템플릿 태그 (`{% load %}` 보다 먼저)
- [x] 교재 p.10 : ①②③④ 다음 `5)` → `⑤`
- [x] `base.html` : `<meta charset>` · viewport 없음 · CSS 4.5.2 ↔ JS 4.4.1
- [x] `post_list.html` : `{{ post.author | upper }}` → `{{ p.author | upper }}` (어제부터) · 갈래마다 같은 아이콘
- [x] `post_detail.html` : `<h5>{{ post.hook_text }}</h5>` → `{% if post.hook_text %}` 로 감싸기
- [x] `navbar.html` : `&nbsp` → `&nbsp;` (4줄 · 7곳)
- [x] `blog/urls.py` · `single_pages/urls.py` 주석 `'http:127.0.0.1…'` → `http://` · `single_pages/views.py` 주석 '레더링' → '렌더링'
- [x] `file_upload` : 확장자 제한 없음 → `FileExtensionValidator` · 보충 p.10 `Download<a>` → `</a>`

**직접 해본 것**
- 어제 폴더와 `ast` 비교 · `manage.py test -v 2` · 템플릿을 망가뜨려 FAIL / ERROR 비교
- 상속 템플릿 줄 수 · 응답이 거친 템플릿 목록 · `extends` 규칙 5가지 실험 · 어제 템플릿과 화면 글자 비교
- `string_if_invalid` 로 빈 변수 드러내기 · `test_extra.py` 로 TDD (대문 · 자기소개 상속)
- 관리자로 한글 · 공백 · 대문자 확장자 · 확장자 없는 파일 첨부 · 메서드 전 / 후 다운로드 버튼 · 응답 헤더 · Playwright 내려받기 이름 · 글 삭제 후 남는 파일 · HTML 첨부와 `FileExtensionValidator`

**막혔던 부분 / 질문**
- [ ] 대문 · 자기소개는 사이드바 없는 `base.html` 이 따로 필요할까, 아니면 사이드바를 `{% block side_area %}` 로 뺄까?
- [ ] `hook_text` · `author`(ForeignKey) · `category` · `tags` · 댓글을 모델에 추가하면 상세 템플릿의 빈칸이 하나씩 채워질까? — 그때마다 테스트도 하나씩?
- [ ] 상세 페이지 테스트(`test_post_detail`)를 수업 `tests.py` 에도 넣으려면 `setUp` 에서 글을 미리 만들어 두는 편이 나을까?
- [ ] 배포할 때 `_media/` 는 어디에 두고 `Content-Disposition: attachment` 는 누가 붙일까?

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Django 문서 — [템플릿 상속](https://docs.djangoproject.com/en/5.2/ref/templates/language/#template-inheritance) · [`extends`](https://docs.djangoproject.com/en/5.2/ref/templates/builtins/#extends) · [`include`](https://docs.djangoproject.com/en/5.2/ref/templates/builtins/#include) · [`string_if_invalid`](https://docs.djangoproject.com/en/5.2/ref/templates/api/#how-invalid-variables-are-handled)
- Django 문서 — [테스트 작성 · 실행](https://docs.djangoproject.com/en/5.2/topics/testing/overview/) · [테스트 도구 (`Client`)](https://docs.djangoproject.com/en/5.2/topics/testing/tools/) · [`FileField`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#filefield) · [파일 다루기](https://docs.djangoproject.com/en/5.2/topics/files/) · [`FileExtensionValidator`](https://docs.djangoproject.com/en/5.2/ref/validators/#fileextensionvalidator) · [개발 중 업로드 파일 제공 (`static()`)](https://docs.djangoproject.com/en/5.2/howto/static-files/#serving-files-uploaded-by-a-user-during-development)
- [Beautiful Soup 문서](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) · MDN — [`<a download>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/a#download) · [`Content-Disposition`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Disposition)
- [Font Awesome 시작하기](https://fontawesome.com/start) · [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) · [django-cleanup (PyPI)](https://pypi.org/project/django-cleanup/) · 도구 — [Playwright for Python](https://playwright.dev/python/)
