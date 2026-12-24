---
day: 075
date: 2026-12-23
weekday: 수
week: 17
phase: AI 활용 애플리케이션 개발
title: Django 5일차 — 작성자 ForeignKey(User) · 마이그레이션 0005 (default=1 · CASCADE) / 0006 (null=True · SET_NULL) · on_delete · 작성자 없는 글 표시 · null vs blank · N + 1 쿼리 · select_related
tags: django, models, foreignkey, user, auth-user, author, one-to-many, on-delete, cascade, set-null, protect, null, blank, makemigrations, one-off-default, preserve-default, sqlmigrate, integrityerror, fields-e320, related-name, post-set, lookup-across-relationships, default-if-none, upper-filter, admin, required-field, password-validation, n-plus-1, select-related, capturequeriescontext, listview, queryset, auth-user-model, testcase, playwright, chromium
---

# Day 075 · 2026-12-23 (수)

`AI 활용 애플리케이션 개발` · 17주차

> **한 줄 요약** — 글에 **작성자 `author = ForeignKey(User)`** 를 붙였다. 처음 만든 `0005` 는 `on_delete=CASCADE` 에 기존 글을 1번 사용자로 채우는 `default=1` 이었고, 바로 `0006` 에서 **`null=True, on_delete=SET_NULL`** 로 바꿨다. 실제로 지워 보니 `CASCADE` 는 학생을 지울 때 그 글 2개도 사라졌고(글 3개 → 1개), `SET_NULL` 은 글이 남고 작성자만 `None` 이 됐다. 1번 사용자가 없는 DB 에서는 `0005` 가 `IntegrityError` 로 멈췄다. 작성자가 없는 글은 템플릿의 `| upper` 때문에 **`NONE`** 으로 보였고, 목록은 글 20개에 쿼리 22번(N + 1)이 나가다가 `select_related('author')` 로 2번이 됐다. 어제 📝 로 적은 목록의 `post.author` → `p.author` 는 오늘 고쳐졌다.

📂 실습 노트북
- [`lecture/django_author_foreignkey.ipynb`](./lecture/django_author_foreignkey.ipynb) — 달라진 파일 · `sqlmigrate 0005` / `0006` · `IntegrityError` · `CASCADE` vs `SET_NULL` · 작성자 표시 · 관리자 · N + 1 · 테스트

📊 수업 파일 → [`lecture/work5/`](./lecture/work5/) — [`blog/models.py`](./lecture/work5/blog/models.py) · [`0005_post_author.py`](./lecture/work5/blog/migrations/0005_post_author.py) · [`0006_alter_post_author.py`](./lecture/work5/blog/migrations/0006_alter_post_author.py) · [`post_list.html`](./lecture/work5/blog/templates/blog/post_list.html) · [`post_detail.html`](./lecture/work5/blog/templates/blog/post_detail.html) 등 39개 (받은 그대로 · `SECRET_KEY` 값만 `****` · `db.sqlite3` · `_media` 제외)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값 · 화면은 실제 실행 결과 · 무작위 사진은 회색 대체 이미지)
📖 교재 → 오늘 내용(모델 관계 · `ForeignKey` · `on_delete`)은 `교재14 · 30. Django 프레임워크` · 보충 교재에 **없다** (두 교재는 Day 071~074 에서 모두 다룸) — [Django 공식 문서](https://docs.djangoproject.com/en/5.2/ref/models/fields/#foreignkey)로 보충
⚙️ **설치 · 실행** — `pip install django pillow beautifulsoup4` → 받은 폴더에서 `migrate` → `createsuperuser` → `runserver` → `/admin/` 에서 글 작성자 선택. 노트북은 `pip install "Django==5.2.20" pillow beautifulsoup4 playwright` → `python -m playwright install chromium` (수업 폴더는 건드리지 않고 임시 복사본에서 실험)

> **받은 폴더** — 12-24 에 내려받은 `work5` 이지만, 마이그레이션 파일과 수업 DB 기록상 `0005` · `0006` 은 12-23 수업 중에 만들고 적용했다. 같은 날 받은 상권 분석 에이전트 완성본은 [Day 076](../2026-12-24/README.md) 에 정리했다.

> **출력 표시** — `$ python …` 명령과 출력 · `← 종료 코드 1` 일부러 낸 오류 · `📝` 고칠 점 · 보충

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

## 정리

| 주제 | 기억할 것 |
|---|---|
| `ForeignKey` | 다른 표의 `id` 를 가리키는 열(`author_id`) · 1 : N · `post.author` / `user.post_set` / `author__username` |
| 마이그레이션 | 기존 행이 있는데 비울 수 없는 열 → 일회성 기본값(`default=1`) · 그 값의 사용자가 있어야 함 |
| `on_delete` | `CASCADE`(같이 삭제) · `SET_NULL`(`null=True` 필수) · `PROTECT`(삭제 막음) |
| `null` vs `blank` | `null` = DB 의 NULL · `blank` = 폼에서 비워도 됨 — 관리자에서 선택 사항으로 하려면 둘 다 |
| 템플릿 | 비어 있을 수 있는 관계는 `default_if_none` · `{% if %}` |
| 성능 | 목록에서 관계를 따라가면 N + 1 → `select_related`(FK) · `prefetch_related`(역방향 · M : N) |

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

**직접 해본 것**
- 어제 폴더와 `ast` 비교 · `sqlmigrate 0005` / `0006`
- 사용자 없이 글을 만든 DB 에 `0005` 적용(`IntegrityError`) → 사용자 생성 후 적용
- `models.py` 를 `CASCADE` 로 바꾼 복사본 vs 수업 `SET_NULL` 복사본에서 같은 사용자 삭제 · `null` 없는 `SET_NULL` → `fields.E320`
- BeautifulSoup 으로 목록 · 상세의 작성자 글자 확인 · Playwright 로 관리자에서 작성자 비우고 저장 · 비밀번호 검증기
- `CaptureQueriesContext` 로 글 수별 쿼리 수 · `select_related` 전 / 후 · 수업 테스트 실행

**막혔던 부분 / 질문**
- [ ] 글쓰기 화면을 관리자 대신 직접 만들면(`CreateView`) 작성자를 **로그인한 사용자로 자동** 넣을 수 있을까? (`form.instance.author = self.request.user`)
- [ ] 상세 템플릿의 `{% if user.is_authenticated and user == post.author %}` 수정 버튼은 언제 쓰게 될까?
- [ ] 카테고리 · 태그는 `ForeignKey` 일까 `ManyToManyField` 일까?
- [ ] 댓글(`comment_set`)도 글 · 사용자 두 곳을 가리키는 `ForeignKey` 두 개일까?

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Django 문서 — [`ForeignKey`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#foreignkey) · [`on_delete`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#django.db.models.ForeignKey.on_delete) · [`null`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#null) · [`blank`](https://docs.djangoproject.com/en/5.2/ref/models/fields/#blank) · [관계를 건너는 조회](https://docs.djangoproject.com/en/5.2/topics/db/queries/#lookups-that-span-relationships)
- Django 문서 — [마이그레이션](https://docs.djangoproject.com/en/5.2/topics/migrations/) · [`select_related`](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#select-related) · [DB 접근 최적화](https://docs.djangoproject.com/en/5.2/topics/db/optimization/) · [`default_if_none`](https://docs.djangoproject.com/en/5.2/ref/templates/builtins/#default-if-none) · [사용자 모델 참조 (`AUTH_USER_MODEL`)](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/#referencing-the-user-model) · [비밀번호 검증](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/#password-validation)
- 도구 — [Playwright for Python](https://playwright.dev/python/) · [Beautiful Soup 문서](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
