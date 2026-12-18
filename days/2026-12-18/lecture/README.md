# 2026-12-18 수업 실습 — Django 2일차 (URL · View · Template · auto_now) + BERT 파인튜닝 (NSMC 감성 분석)

| 파일 | 내용 |
|---|---|
| [`work5/`](./work5/) | 수업 Django 프로젝트 원본 — [Day 071](../../2026-12-17/lecture/work5/) 에 이어서 `blog/urls.py` · `views.index` · `templates/blog/index.html` · `migrations/0002_…` 추가 (24개 파일) |
| `work5/django_project/settings.py` | 📝 `SECRET_KEY` 값만 `'django-insecure-****'` 로 가렸다 (나머지는 받은 그대로) |
| [`BERT_finetuning.ipynb`](./BERT_finetuning.ipynb) | 수업 노트북 원본 (받은 그대로 · 수업 GPU 실행 출력 포함) — NSMC 영화 리뷰 감성 분석 : 다국어 BERT · KLUE BERT · KcELECTRA |
| [`django_urls_views_templates.ipynb`](./django_urls_views_templates.ipynb) | 어제와 달라진 파일 → **`/blog/` 가 화면이 되기까지**(`resolve` · Chromium 접속 · 자동 이스케이프) → **`0002` 마이그레이션이 기존 글에 넣는 값**(`sqlmigrate` · 테이블 다시 만들기) → `auto_now_add` vs `auto_now` · **`update()` 함정** · `USE_TZ=False` → 템플릿 고쳐 보기(`order_by` · `date` · `truncatechars` · `{% empty %}`) |
| [`bert_finetuning_nsmc.ipynb`](./bert_finetuning_nsmc.ipynb) | 수업 노트북 정리 — 데이터 정리 · **토크나이저 3종 비교**(전체 학습 데이터 토큰 수) · 입력 3종(`input_ids` · `attention_mask` · `token_type_ids`) · 📼 수업 GPU 결과 · **🧪 CPU 재현(세 모델 모두 학습 · KcELECTRA 고침)** · 다국어 BERT `missing keys` 경고 원인 · 저장 · `id2label` · 새 문장 예측 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 — 모든 값 · 화면은 실제 실행 결과 (Django 5.2.20 · Chromium · transformers 5.27.1) |

**올리지 않은 것** — `db.sqlite3` (관리자 계정 · 수업 중 쓴 글) · `__pycache__/` · `.vscode/` · NSMC 데이터 파일(`ratings_train.txt` · `ratings_test.txt` — [e9t/nsmc](https://github.com/e9t/nsmc) 에서 받는다, 노트북이 없으면 자동으로 받음) · 학습한 모델 가중치. 수업 `.py` · `.html` 파일은 `SECRET_KEY` 한 줄 말고는 받은 그대로(CRLF 포함)이고, 고칠 점은 노트북의 📝 에 적었다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| `$ python manage.py …` · `--- 제목 ---` | 실행한 명령 · `shell -c` 코드와 그 출력 |
| 📼 | 수업 출력을 옮겨 적은 값 (GPU · 전체 데이터 — CPU 로는 수십 시간) |
| 🧪 | 이 노트북에서 작은 부분 데이터(학습 1,600 · 검증 400 · 평가 1,000 · 1 epoch)로 CPU 실제 실행 |
| 표시 없음 | 이 노트북에서 실제로 실행 |
| `📝` | 수업 파일에서 고칠 점 · 보충 |

두 노트북 모두 실제로 끝까지 실행 · 오류(파이썬) 0.

## 실행 방법
1. Django : `cd work5` → `python manage.py migrate` → `python manage.py createsuperuser` → `python manage.py runserver` → `http://127.0.0.1:8000/blog/` (글은 관리자 `/admin/` 에서 작성)
2. Django 노트북 : `pip install "Django==5.2.20" playwright` → `python -m playwright install chromium` → 실행 (약 30초) — 어제 폴더(`../../2026-12-17/lecture/work5`)와 비교하는 칸은 저장소 구조 그대로일 때 동작
3. BERT 노트북 : `pip install torch transformers accelerate scikit-learn pandas` → 실행 (CPU 2코어 약 20분 · 모델 3개 약 1.7GB 내려받음). 수업처럼 전체 데이터로 학습하려면 GPU 에서 수업 노트북 [`BERT_finetuning.ipynb`](./BERT_finetuning.ipynb) 를 사용
4. 정리 환경 : Python 3.13 · Django 5.2.20 · `torch 2.16 (CPU)` · `transformers 5.27.1` (수업과 같은 버전) · `playwright 1.63` (Chromium 158)

## 결과 요약
| 실습 | 결과 |
|---|---|
| 달라진 파일 | 새 파일 3개(`blog/urls.py` · `index.html` · `0002`) · 고친 파일 5개(`urls.py` · `views.py` · `models.py` · `admin.py` · `settings.py`) |
| `/blog/` | 200 · `<h3>[1]첫 번째 글</h3>` … · 제목 `<b>굵게?</b>` 는 `&lt;b&gt;` 로 바뀌어 글자 그대로 (자동 이스케이프) · `resolve('/blog/')` → `blog.views.index` |
| `/` · `/blog/1/` | 둘 다 **404** — 주소가 생기자 어제의 로켓 환영 화면은 사라짐 · 글 상세 주소는 아직 없음 |
| `0002` | SQLite 는 `new__blog_post` 를 만들어 복사하는 방식 · 기존 글 3개의 `updated_at` 이 **모두 migrate 시각** (수업 DB 도 글 1~3 이 `10:32:22.96` 으로 같음) · 열 순서 `… updated_at, created_at` |
| auto_now | `save()` 마다 `updated_at` 갱신 · **`QuerySet.update()` 는 갱신 안 됨** · `created_at` 은 처음 한 번 · `USE_TZ=False` → `tzinfo=None` 한국 시각 |
| 템플릿 고치기 | `order_by('-pk')` 로 최신 글 먼저 · 날짜 · 내용 20자 · 글이 없으면 `아직 글이 없습니다.` |
| 데이터 | 학습 149,995 → 학습 119,996 · 검증 29,999 · 평가 49,997 (누락 5 · 3 제거) · 긍정 비율 약 0.50 |
| 토큰화 | 예문 토큰 수 다국어 35 · KLUE 32 · KcELECTRA 20 · 리뷰 토큰 수 90% 지점 **50 · 42 · 34** (`[CLS]` · `[SEP]` 2칸 별도) |
| 📼 수업 GPU | 다국어 BERT 2 epoch 15분 → 평가 정확도 **0.8602** · KLUE BERT 1 epoch 6분 → **0.8989** · KcELECTRA NameError 로 미실행 |
| 🧪 CPU 재현 | 50 step(약 3~5분) → 다국어 0.634 · KLUE 0.831 · **KcELECTRA 0.860** (평가 1,000개) |
| missing keys 경고 | 다국어 BERT 체크포인트만 `LayerNorm.gamma/beta` 이름 → `load_best_model_at_end` 가 LayerNorm 50개를 못 읽음 · `from_pretrained` 로 읽으면 정상 |
| 예측 | `배우들 연기가 정말 최고였어요` positive 0.962 · `시간 아깝다 돈 아깝다` negative 0.943 · `그냥 그랬음` negative 0.630 |
