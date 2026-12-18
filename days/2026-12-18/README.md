---
day: 072
date: 2026-12-18
weekday: 금
week: 16
phase: AI 활용 애플리케이션 개발
title: Django 2일차 — include · urls.py · View(render) · Template · auto_now / auto_now_add 마이그레이션 + BERT 파인튜닝 — NSMC 감성 분석 (다국어 BERT · KLUE BERT · KcELECTRA)
tags: django, urls, include, path, view, render, template, template-for, autoescape, xss, queryset, order-by, auto-now, auto-now-add, update, migration, sqlmigrate, sqlite, use-tz, time-zone, bert, klue, kcelectra, multilingual-bert, fine-tuning, transformers, trainer, training-arguments, tokenizer, wordpiece, input-ids, attention-mask, token-type-ids, padding, truncation, nsmc, sentiment-analysis, text-classification, load-best-model-at-end, id2label, pipeline, playwright, chromium
---

# Day 072 · 2026-12-18 (금)

`AI 활용 애플리케이션 개발` · 16주차

> **한 줄 요약** — 두 수업. **Django** 는 `/blog/` 주소를 `include('blog.urls')` → `views.index` → 템플릿으로 이어 글 목록 화면을 만들었다. 실제로 띄워 보니 `{{ p }}` 가 `[1]첫 번째 글` 로 찍히고, 제목에 넣은 `<b>` 태그는 **자동 이스케이프**로 글자 그대로 나왔으며, 주소가 생기자 `/` 의 환영 화면은 404 로 바뀌었다. 새 마이그레이션 `0002` 는 기존 글의 `updated_at` 에 **모두 migrate 한 순간의 시각**을 넣었고(수업 DB 도 글 1~3 이 같은 값), `auto_now` 는 `save()` 때만 바뀌고 **`QuerySet.update()` 로는 바뀌지 않았다**. **BERT 파인튜닝**은 네이버 영화 리뷰 15만 개로 감성 분류를 학습했다 — 수업 GPU 결과 KLUE BERT 1 epoch(0.8989)가 다국어 BERT 2 epoch(0.8602)보다 높았다. 수업에서 NameError 로 멈춘 KcELECTRA 는 빠진 토크나이저 · Dataset 을 만들어 CPU 부분 데이터로 학습해 세 모델 중 가장 높은 0.860 을 얻었다. 다국어 BERT 학습 끝의 긴 `missing keys` 경고는 체크포인트의 `LayerNorm.gamma/beta` 옛 이름 때문임을 확인했다.

📂 실습 노트북
- [`lecture/django_urls_views_templates.ipynb`](./lecture/django_urls_views_templates.ipynb) — 어제와 달라진 파일 · 요청 흐름 · 자동 이스케이프 · 0002 마이그레이션 · auto_now · 템플릿 고치기
- [`lecture/bert_finetuning_nsmc.ipynb`](./lecture/bert_finetuning_nsmc.ipynb) — 데이터 · 토크나이저 3종 · 입력 3종 · 📼 수업 결과 · 🧪 CPU 재현 3모델 · 경고 원인 · 저장 · 예측

📊 수업 파일 → [`lecture/work5/`](./lecture/work5/) — [`django_project/urls.py`](./lecture/work5/django_project/urls.py) · [`blog/urls.py`](./lecture/work5/blog/urls.py) · [`blog/views.py`](./lecture/work5/blog/views.py) · [`blog/templates/blog/index.html`](./lecture/work5/blog/templates/blog/index.html) · [`blog/models.py`](./lecture/work5/blog/models.py) · [`0002_…py`](./lecture/work5/blog/migrations/0002_post_updated_at_alter_post_created_at.py) 외 (받은 그대로 · `SECRET_KEY` 값만 `****` · `db.sqlite3` 제외) · [`lecture/BERT_finetuning.ipynb`](./lecture/BERT_finetuning.ipynb) (수업 노트북 원본)
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (모든 값 · 화면은 실제 실행 결과)
📖 교재 → 교재 PDF 없이 프로젝트 폴더 · 노트북만 받았다 (Django · Hugging Face 공식 문서 링크를 아래에 정리)
⚙️ **설치 · 실행** — Django : 받은 폴더에서 `migrate` → `createsuperuser` → `runserver` → `/blog/`. BERT : 수업은 GPU(전체 데이터 · 15분 + 6분), 정리 노트북은 CPU 부분 데이터(약 20분). 데이터는 [NSMC](https://github.com/e9t/nsmc) (노트북이 없으면 자동으로 받음)

> **출력 표시** — `$ python …` 명령과 출력 · 📼 수업 GPU 출력 옮김 · 🧪 CPU 부분 데이터로 실제 실행 · `📝` 고칠 점 · 보충

---

## Part 1. Django 2일차

### 1. 주소가 화면이 되기까지

```python
# django_project/urls.py
urlpatterns = [path('blog/', include('blog.urls')), path('admin/', admin.site.urls)]
# blog/urls.py
urlpatterns = [path('', views.index)]
# blog/views.py
def index(request):
    posts = Post.objects.all()
    return render(request, 'blog/index.html', {'posts': posts})
```

![요청 흐름](./lecture/images/anim_01_request_flow.gif)

🎬 `/blog/` 요청이 ① 브라우저 → ② 프로젝트 `urls.py`(`blog/` 를 떼고 남은 `''` 를 넘김) → ③ `blog/urls.py` → ④ `views.index`(DB 에서 글 3개) → ⑤ 템플릿 `{% for %}` → ⑥ HTML 응답으로 이어지는 과정. 값은 `resolve('/blog/')` 와 실제 응답에서 확인했다.

- `{{ p }}` = 모델의 `__str__` → `[1]첫 번째 글` (📝 `[pk]` 뒤 공백 없음). 제목 `<b>굵게?</b>` 는 `&lt;b&gt;` 로 바뀌어 글자 그대로 — **자동 이스케이프**(XSS 방지).
- `/` 와 `/blog/1/` 은 404 — 어제의 로켓 화면은 `urls.py` 에 `admin/` 만 있을 때만 나온다. 글 상세 주소는 다음 단계.
- 📝 프로젝트 `urls.py` 설명의 '`path()` 두 번째 매개변수 = 연결 url' → **그 주소에서 실행할 view**(또는 `include()`). `blog/urls.py` 주석 `http:127.0.0.1/blog/` → `http://127.0.0.1:8000/blog/` · 쓰지 않는 `admin` import.

### 2. `0002` 마이그레이션과 `auto_now`

```python
created_at = models.DateTimeField(auto_now_add=True)   # 처음 저장할 때 한 번
updated_at = models.DateTimeField(auto_now=True)       # 저장할 때마다
```

![auto_now 실험](./lecture/images/anim_02_auto_now.gif)

🎬 `0001` 상태의 글 2개에 `0002` 를 적용한 뒤 `create` → `save()` → `update()` → `save()` 를 차례로 실행한 실제 값. 주황 = 바뀐 칸.

| 실험 | 결과 |
|---|---|
| `0002` 적용 | 기존 글의 `updated_at` = **모두 migrate 시각** (`makemigrations` 가 기본값을 묻지 않음) — 수업 DB 도 글 1~3 이 `2026-12-18 10:32:22.96…` 으로 같다 |
| `sqlmigrate blog 0002` | SQLite 는 `new__blog_post` 를 만들어 복사 → 옛 테이블 삭제 → 이름 변경 · 열 순서가 `… updated_at, created_at` 으로 |
| `save()` | `updated_at` 만 바뀜 · `created_at` 그대로 |
| `QuerySet.update()` | 📝 **`updated_at` 이 바뀌지 않음** — `save()` 를 거치지 않으므로 |

📝 `USE_TZ = False` 로 시각이 시간대 없는 한국 시각이 되었다. Django 5.0 부터 기본값 · 공식 권장은 `USE_TZ = True` (+ `TIME_ZONE = 'Asia/Seoul'` 이면 화면에는 한국 시각). `LANGUAGE_CODE` 는 아직 `'en-us'`.

### 3. 템플릿 고쳐 보기

`posts = Post.objects.order_by('-pk')` (📝 `all()` 은 순서 보장 없음) + `{{ p.title }}` · `{{ p.created_at|date:"Y-m-d H:i" }}` · `{{ p.content|truncatechars:20 }}` · `{% empty %}아직 글이 없습니다.` — 노트북에서 복사본으로 실행해 화면을 확인했다.

---

## Part 2. BERT 파인튜닝 — NSMC 감성 분석

### 4. 데이터 · 토크나이저

| | 학습 | 검증 | 평가 |
|---|---|---|---|
| 리뷰 수 (누락 제거 · 8:2 분할 · `stratify`) | 119,996 | 29,999 | 49,997 |

![토크나이저 비교](./lecture/images/anim_03_tokenizers.gif)

🎬 같은 문장을 세 토크나이저로 자른 결과(다국어 35 · KLUE 32 · KcELECTRA 20 토큰)와 학습 리뷰 149,995개의 토큰 수 분포. 한국어 어휘가 많을수록 토큰이 적다 — 90% 지점 **50 · 42 · 34**.

📝 `tokenize()` 는 `[CLS]` · `[SEP]` 를 세지 않는다 → `max_length=42` 면 리뷰 토큰은 40개까지 (90% 를 온전히 담으려면 +2).

### 5. 모델 입력

![입력 3종](./lecture/images/anim_04_padding_inputs.gif)

🎬 KLUE 토크나이저가 리뷰 세 개를 `max_length=42` 입력으로 만드는 과정 — `[CLS]`(2) … `[SEP]`(3), 짧으면 `[PAD]`(0)로 채우고 `attention_mask` 0, 120토큰짜리 리뷰는 40토큰만 남는다. 한 문장이라 `token_type_ids` 는 모두 0.

### 6. 결과

![미세 조정 결과](./lecture/images/anim_05_finetune_results.gif)

🎬 왼쪽은 🧪 CPU 재현(학습 1,600개 · 1 epoch · 50 step)의 학습 손실, 오른쪽은 📼 수업 GPU 전체 데이터와 🧪 CPU 부분 데이터의 평가 정확도.

| 모델 | 📼 수업 GPU (평가 49,997개) | 🧪 CPU 재현 (평가 1,000개) |
|---|---|---|
| 다국어 BERT `bert-base-multilingual-cased` (max 50) | 2 epoch · 15분 08초 · **0.8602** | 283초 · 0.634 (손실이 거의 안 줄어듦) |
| KLUE BERT `klue/bert-base` (max 42) | 1 epoch · 6분 14초 · **0.8989** (저장 후 다시 불러도 같음) | 226초 · 0.831 |
| KcELECTRA `beomi/KcELECTRA-base-v2022` (max 34) | 📝 NameError — 실행 안 됨 | 185초 · **0.860** |

- 📝 **KcELECTRA 칸** : `electra_tokenizer` · `electra_train_dataset` 등을 만들지 않아 `NameError` — 토크나이저 · 입력 · Dataset 을 만들어 학습 (노트북 §6).
- 📝 **코드와 출력이 다름** : 설정은 `num_train_epochs=3` · `2` · `per_device_eval_batch_size=64` 인데 출력은 `Epoch 2/2` · `Epoch 1/1` · 평가 `6250/6250`(= 배치 8). 실행 뒤 설정을 고치고 다시 실행하지 않은 것.
- 📝 **`missing keys … LayerNorm` 경고** : 다국어 BERT 원본이 옛 이름 `LayerNorm.gamma/beta` 를 써서 체크포인트도 그 이름으로 저장되고, `load_best_model_at_end` 의 다시 읽기가 LayerNorm 50개를 못 맞춘다. 수업은 마지막 epoch 가 최적이라 영향 없음 · 최적이 앞 epoch 면 `from_pretrained(best_model_checkpoint)` 로 다시 불러 평가.
- 📝 학습률 `1e-4` 는 BERT 미세 조정에 큰 편 (권장 2e-5 ~ 5e-5) · `id2label` 을 바꿀 때 `label2id` 도 함께.

---

## 정리

| 주제 | 기억할 것 |
|---|---|
| URL | 프로젝트 `urls.py` 는 앱으로 넘기기(`include`) · 앱 `urls.py` 가 view 를 고름 · `name=` 붙이기 |
| View · Template | `render(request, '앱/파일.html', {이름: 값})` · `{% for %}` · `{{ }}` 는 자동 이스케이프 · 필터 `date` · `truncatechars` |
| auto_now | `auto_now_add` 처음 한 번 · `auto_now` 는 `save()` 마다 (`update()` 제외) · 추가할 때 기존 행엔 migrate 시각 |
| 시간대 | `USE_TZ=True` + `TIME_ZONE='Asia/Seoul'` 권장 |
| 토크나이저 | 한국어 전용 어휘일수록 토큰이 적다 · `max_length` 는 특수 토큰 2칸 포함 |
| 입력 | `input_ids` · `attention_mask`(PAD 무시) · `token_type_ids`(문장 쌍) |
| 미세 조정 | 사전 학습 모델 + 새 분류층 (`MISSING classifier.*` 는 정상) · `Trainer` + `TrainingArguments` · 한국어 모델이 다국어보다 정확 |

## 🔁 복습

**수업 파일에서 고칠 점 (📝)**
- [x] 프로젝트 `urls.py` 설명 : `path()` 두 번째 = 실행할 view (또는 `include`)
- [x] `blog/urls.py` : 쓰지 않는 `admin` import · 주석 `http:127.0.0.1/blog/` → `http://127.0.0.1:8000/blog/` · `name='index'`
- [x] `blog/models.py` : `__str__` 공백 (`[1]첫 번째 글`)
- [x] `blog/views.py` : `all()` → `order_by('-pk')`
- [x] `settings.py` : `USE_TZ = False` → 권장 `True` · `LANGUAGE_CODE` 아직 `en-us`
- [x] BERT KcELECTRA 칸 : 토크나이저 · Dataset 미정의 → NameError
- [x] BERT 학습 설정 : 코드(epoch 3 · 2 · 평가 배치 64)와 출력(2 · 1 · 8) 불일치
- [x] BERT `max_length` : `[CLS]` · `[SEP]` 2칸 포함
- [x] BERT KLUE Dataset 출력 글자 `BERT 다국어 모델` → `BERT 한국어 모델`
- [x] BERT `id2label` 만 변경 → `label2id` 도

**직접 해본 것**
- 어제 폴더와 오늘 폴더를 `ast` 로 비교 · `resolve('/blog/')` · Chromium 으로 `/blog/` · `/` · `/blog/1/` 접속 · 자동 이스케이프 확인
- `sqlmigrate blog 0002` · `0001` 상태 DB 에 글을 넣고 `0002` 적용 → `updated_at` 확인 · 수업 DB(읽기 전용)의 `updated_at` · 적용 기록 대조
- `save()` · `update()` 로 `auto_now` 비교 · 템플릿 필터 · `{% empty %}`
- NSMC 전체 학습 리뷰를 세 토크나이저로 토큰화 · 90% 지점 · 입력 3종 출력
- CPU 에서 세 모델 미세 조정(부분 데이터) · 체크포인트 LayerNorm 이름 확인 · `id2label` 변경 · `pipeline` 으로 새 리뷰 예측

**막혔던 부분 / 질문**
- [ ] 글 상세 페이지 `/blog/1/` 는 `path('<int:pk>/', views.single_post_page)` 처럼 만들까? 목록에서 링크는 `{% url %}` 로?
- [ ] 템플릿이 늘면 공통 틀(`base.html`)과 `{% extends %}` · `{% block %}` 으로 나눌 수 있을까? (`single_pages` 앱의 대문 · 자기소개)
- [ ] KcELECTRA 를 GPU · 전체 데이터로 학습하면 KLUE BERT 0.8989 를 넘을까? (`EarlyStoppingCallback(patience=1)` 포함)
- [ ] 학습한 감성 분석 모델을 Django view 에서 불러 리뷰를 입력받아 결과를 보여 줄 수 있을까?

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

## 🔗 참고 링크
- Django 문서 — [튜토리얼 3 (View · Template)](https://docs.djangoproject.com/en/5.2/intro/tutorial03/) · [URL 디스패처](https://docs.djangoproject.com/en/5.2/topics/http/urls/) · [`render()`](https://docs.djangoproject.com/en/5.2/topics/http/shortcuts/) · [템플릿 언어](https://docs.djangoproject.com/en/5.2/ref/templates/language/) · [내장 태그 · 필터](https://docs.djangoproject.com/en/5.2/ref/templates/builtins/)
- Django 문서 — [`DateTimeField` (auto_now)](https://docs.djangoproject.com/en/5.2/ref/models/fields/#datetimefield) · [`QuerySet.update()`](https://docs.djangoproject.com/en/5.2/ref/models/querysets/#update) · [시간대](https://docs.djangoproject.com/en/5.2/topics/i18n/timezones/) · [마이그레이션](https://docs.djangoproject.com/en/5.2/topics/migrations/)
- Hugging Face — [텍스트 분류 (미세 조정)](https://huggingface.co/docs/transformers/tasks/sequence_classification) · [Trainer](https://huggingface.co/docs/transformers/main_classes/trainer) · [토크나이저 — padding · truncation](https://huggingface.co/docs/transformers/pad_truncation)
- 모델 · 데이터 — [klue/bert-base](https://huggingface.co/klue/bert-base) · [google-bert/bert-base-multilingual-cased](https://huggingface.co/google-bert/bert-base-multilingual-cased) · [beomi/KcELECTRA-base-v2022](https://huggingface.co/beomi/KcELECTRA-base-v2022) · [NSMC](https://github.com/e9t/nsmc)
- 도구 — [Playwright for Python](https://playwright.dev/python/)
