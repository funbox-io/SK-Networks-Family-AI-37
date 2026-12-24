# 2026-12-23 수업 실습 — Django 5일차 : 작성자 `author = ForeignKey(User)` · 마이그레이션 `0005` / `0006` · `on_delete`

| 파일 | 내용 |
|---|---|
| [`work5/`](./work5/) | 수업 Django 프로젝트 원본 — [Day 074](../../2026-12-22/lecture/work5/) 에 이어서 **`author` ForeignKey** · 마이그레이션 **`0005_post_author`** · **`0006_alter_post_author`** · 목록 템플릿의 `p.author` 수정 (39개 파일) |
| `work5/django_project/settings.py` | 📝 `SECRET_KEY` 값만 `'django-insecure-****'` 로 가렸다 (나머지는 받은 그대로) |
| `work5/blog/templates/blog/ori/post_list.html` | 어제 폴더에는 없던 파일 — [Day 073](../../2026-12-21/lecture/work5/blog/templates/blog/ori/post_list.html) 의 것과 같은 파일이 다시 들어 있다 |
| [`django_author_foreignkey.ipynb`](./django_author_foreignkey.ipynb) | 지난 시간과 달라진 파일 → **`sqlmigrate 0005` · `0006`** · 1번 사용자가 없으면 `IntegrityError` → **`CASCADE` vs `SET_NULL`**(사용자를 지우면 글은?) · `fields.E320` → 작성자 없는 글이 **`NONE`** 으로 보임 → 관리자에서 작성자가 필수인 이유(`blank`) · 비밀번호 검증기 → **N + 1 쿼리 · `select_related`** → 수업 테스트 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값 · 화면은 실제 실행 결과 (Django 5.2.20 · Chromium) |

**받은 폴더** — `work5-20261224T121129Z-1-001\work5` (12-24 에 내려받은 폴더). 마이그레이션 파일 · 수업 DB 기록으로 보면 `0005` 는 **12-23 09:38**, `0006` 은 **10:18** 에 만들어 적용했고, 그 뒤 작성자 없는 글 2개(5 · 6번)를 만들었다 — 그래서 12-23 수업으로 정리했다.

**올리지 않은 것** — `db.sqlite3` (관리자 계정 · 수업 중 쓴 글 6개) · `_media/` (대표 이미지 · 첨부 파일) · `.vscode/` · `__pycache__/` · 구글 드라이브가 만든 `desktop.ini`. 수업 파일은 `SECRET_KEY` 한 줄 말고는 받은 그대로(CRLF 포함)이고, 고칠 점은 노트북의 📝 에 적었다. 수업 관리자 계정 `james` 의 비밀번호는 저장소에 적지 않는다.

> 화면 캡처의 회색 '대체 이미지' — 수업 템플릿은 대표 이미지가 없는 글에 `picsum.photos` 의 **무작위 실제 사진**을 넣는다. 사람이 찍힌 사진이 나올 수 있어 노트북 · GIF 에서는 회색 이미지로 바꿔 찍었다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ python manage.py …` · `--- 제목 ---` | 실행한 명령 · `shell -c` 코드와 그 출력 |
| `<가림>` · `<프로젝트 폴더>` · `<site-packages>/` | 비밀 키 · 내 컴퓨터 경로를 감춘 자리 |
| `← 종료 코드 1` | 일부러 낸 오류 (`IntegrityError` · `fields.E320`) |
| `📝` | 수업 파일에서 고칠 점 · 보충 |

노트북은 실제로 끝까지 실행 · 파이썬 오류 0 — `IntegrityError` · `fields.E320` · `This field is required.` 는 일부러 낸 결과다. 사용자 · 관리자 비밀번호는 무작위로 만들어 찍지 않았다.

## 실행 방법
1. Django : `pip install django pillow beautifulsoup4` → `cd work5` → `python manage.py migrate` (새 DB 는 글이 없어 `0005` 의 `default=1` 문제가 없다) → `createsuperuser` → `runserver` → `/admin/` 에서 글 작성자 고르기
2. 노트북 : `pip install "Django==5.2.20" pillow beautifulsoup4 playwright` → `python -m playwright install chromium` → 실행 (약 40초) — '지난 시간과 비교' 는 저장소 구조 그대로(`../../2026-12-22/lecture/work5/`)일 때 동작
3. 정리 환경 : Python 3.13 · Django 5.2.20 · beautifulsoup4 4.15 · `playwright 1.63` (Chromium 158)

## 교재 범위
| 교재 | 쪽 | 오늘 노트 |
|---|---|---|
| `교재14 · 30. Django 프레임워크` · `장고django_보충_교재수정` | 오늘 내용(모델 관계 · `ForeignKey` · `on_delete`)은 **교재 · 보충에 없다** — 두 교재는 Day 071~074 에서 모두 다뤘다 | 노트북은 [Django 공식 문서](https://docs.djangoproject.com/en/5.2/ref/models/fields/#foreignkey)로 보충 |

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
| 테스트 | 수업 `test_post_list` 그대로 **OK** |
