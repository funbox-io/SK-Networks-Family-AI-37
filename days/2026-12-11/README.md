---
day: 067
date: 2026-12-11
weekday: 금
week: 15
phase: AI 활용 애플리케이션 개발
title: 팀 프로젝트 — 의류 코디 추천 챗봇(RAG) 리뷰 · 수집 데이터 · 전처리 청크 · Qdrant 벡터 DB · LangGraph 6노드 · Streamlit 앱 (API 키 없이 확인)
tags: python, team-project, 팀프로젝트, rag, chatbot, 챗봇, 코디추천, fashion, langgraph, stategraph, langchain, langchain-qdrant, qdrant, vector-db, embedding, text-embedding-3-small, cosine-similarity, pca, chunking, preprocessing, pytest, streamlit, apptest, pywebview, open-meteo, weather, mock, size-recommendation, regex, pii-masking, data-quality, deduplication, source-reliability, code-review
---

# Day 067 · 2026-12-11 (금)

`AI 활용 애플리케이션 개발` · 15주차

> **한 줄 요약** — 수업 대신 팀 프로젝트 **'오늘의 코디 AI'**(의류 코디 · 고객응대 RAG 챗봇)의 폴더를 모두 읽고, **OpenAI API 키 없이** 돌릴 수 있는 부분을 실제로 실행했다. 전처리는 다시 돌려도 청크 2,235개가 하나도 다르지 않았고 테스트 18개가 통과했다. Qdrant 에 저장된 벡터를 질문 대신 써서 검색 · 필터 · 2D 지도를 확인했고, 날씨 질문은 LangGraph 그래프 전체(`condense → weather_only`)를 키 없이 돌렸다. 그 과정에서 **문서에는 2,242건이라던 DB 가 이 폴더에서는 2,235건이라 공식 교환 · 환불 자료 7건이 빠져 있는 것**, 출처의 73% 가 블로그인 것, '패딩 필요해?' 같은 옷 질문이 날씨만 답하는 분기, 키가 없을 때 mock 이 아니라 오류가 나는 앱 동작(README 와 다름)을 찾았다.

📂 정리 노트북
- [`lecture/team_project_overview_data.ipynb`](./lecture/team_project_overview_data.ipynb) — 프로젝트 구조 · 출처 대장 · 전처리 청크 · 재실행 비교 · 테스트
- [`lecture/qdrant_offline_search.ipynb`](./lecture/qdrant_offline_search.ipynb) — Qdrant 구조 · 저장된 벡터로 검색 · PCA 지도 · 빠진 공식 자료 · 중복 청크
- [`lecture/rag_graph_app_offline.ipynb`](./lecture/rag_graph_app_offline.ipynb) — LangGraph 그래프 · 분기 · 사이즈 규칙 · 안전장치 · 날씨 · Streamlit AppTest

📁 팀 원본 → [`lecture/project/`](./lecture/project/) (코드 · 문서 · 작은 데이터 파일 · 수정하지 않음) — `.env` · 수집 원문 · 청크 · 사이즈표 · `qdrant_db` · 생성 이미지 캐시는 올리지 않음
🖼️ 그림 → [`lecture/images/`](./lecture/images/) — 🎬 **시뮬레이션 애니메이션(GIF) 5개** (팀 폴더의 실제 숫자 · 벡터 · 분기 함수 · 앱 화면) + 앱이 만든 코디 이미지 예시
📖 자료 → 팀 `README.md` · `docs/workflow.md`(팀 작업 기록) · 코드 전체
⚙️ **설치 · 실행** — `py -m pip install -r requirements.txt` → `py -m pip install --no-deps -r requirements-extra.txt` → `py -m streamlit run app.py` (또는 `앱실행.bat`). 노트는 `project/` 자리에 팀 폴더(데이터 포함)를 두고 실행

> **출력 표시** — 표시 없음 = 팀 폴더 사본에서 실제 실행(API 키 없이) · `⏳` 키가 필요해 실행하지 않음 · `📝` 고칠 점 · 확인 필요

---

## 1. 프로젝트 한눈에

![프로젝트 파이프라인 애니메이션](./lecture/images/anim_01_project_pipeline.gif)

🎬 출처 175건(블로그 73%) → txt 5개 · `[문서]` 222개 + 사이즈 CSV 2개 + TPO 가이드 → 청크 2,235개 → 1,536차원 임베딩 · Qdrant → LangGraph 6노드 → Streamlit '오늘의 코디 AI'. 마지막에 문서와 실제 DB 의 차이(2,242 vs 2,235, 공식 자료 0건)가 나온다.

| 파일 | 줄 수 | 역할 |
|---|---|---|
| `src/rag.py` | 2,094 | RAG 본체 — LangGraph · 검색 · 생성 · 사이즈 · 코디 구조화 |
| `app.py` | 1,354 | Streamlit 화면 — 채팅 · 코디 카드 · 사이즈 흐름 · 옷장 |
| `src/preprocess.py` | 948 | 원문 · 사이즈 CSV · TPO JSON → 청크 |
| `src/prompts.py` | 367 | 분류 · 생성 · 코디 · 세탁 · 정책 · 사이즈 프롬프트 |
| `src/build_db_qdrant.py` | 198 | 임베딩 → Qdrant (기본 DB) |
| 그 밖 | — | `weather.py`(Open-Meteo) · `ui_outfit.py` · `outfit_image.py`(이미지 생성) · `mock_answers.py` · `launcher.py`(전용 창) |

---

## 2. 데이터와 전처리

```python
CHUNK_SIZE = 500       # 한 청크의 최대 글자 수
CHUNK_STEP = 400       # 다음 청크 시작 위치까지 이동 (겹침 100자)
```

![청크 길이 애니메이션](./lecture/images/anim_02_chunk_lengths.gif)

🎬 카테고리별 text 청크(1,729개)가 쌓이며 대부분 450~500자에 몰리고 500자를 넘는 것은 없다. 오른쪽은 사이즈표 496개 — 표를 자르지 않아 최대 1,916자다.

- 카테고리 : 사이즈가이드 757 · 체형별코디 448 · 상황별코디 425 · 세탁·보관 314 · 교환·환불 291
- 같은 문서의 이웃 청크 1,507쌍 중 95% 에서 앞 30자가 이전 청크에 들어 있다 — 겹침이 동작한다
- 전처리를 다시 돌리면 2,235개 청크의 내용(text + metadata)이 **모두 같다**, `pytest` 18개 통과
- 📝 출처 175건 중 **블로그가 127건(73%)** — 교환 · 환불 같은 규칙 질문은 공식 자료를 우선해야 한다

---

## 3. Qdrant — 저장된 벡터로 검색해 보기

```python
hits = client.query_points('clothing_cs_docs', query=stored_vector, limit=6)           # 필터 없음
hits = client.query_points(..., query_filter=Filter(must=[FieldCondition(key='category', match=MatchValue(value='교환·환불'))]))
```

![벡터 지도 애니메이션](./lecture/images/anim_03_vector_map.gif)

🎬 2,235개 벡터를 PCA 로 2차원에 그리면 사이즈표(노랑)가 따로 뭉치고 세탁(초록) · 환불(파랑) · 코디(분홍 · 주황)가 다른 방향에 놓인다. '니트 세탁' 청크 벡터(★)로 검색하면 상위 5개가 모두 세탁·보관(0.81~0.75), category 를 교환·환불로 걸면 '줄어들고 물 빠지는 의류 환불'(0.53) 같은 그 안에서 가장 가까운 문서가 나온다.

- 같은 카테고리 평균 코사인 유사도 0.46 vs 다른 카테고리 0.30 — 차이가 크지 않아 **분류 후 필터 검색**이 중요하다
- **📝 공식 자료 7건이 없다** — `docs/workflow.md` 는 '공식 법령 · 고시 7건 추가 → 2,242건' 이지만 이 폴더 DB 는 **2,235건 · `source_type` 0건**이라 `_search_official_returns()` 가 항상 빈 결과다. 또 `build_db_qdrant.py` 는 컬렉션을 지우고 `chunks.jsonl` 만 적재해, 다시 만들면 공식 자료가 또 사라진다 → 공식 7건을 청크에 합치거나 적재 스크립트에 추가 단계 필요
- 📝 본문이 똑같은 청크가 **49쌍** — 같은 글이 두 번 수집됨, 해시로 중복 제거 권장

---

## 4. LangGraph — 6노드와 분기

![LangGraph 분기 애니메이션](./lecture/images/anim_04_langgraph_routing.gif)

🎬 `rag.py` 의 실제 분기 함수(`_route_entry` · `_route_after_classify`)로 질문 5개의 경로를 그렸다. 날씨 질문은 `condense → weather_only` 로 끝나고(실제로 키 없이 실행), '오늘 뭐 입지?' 는 classify=상황별코디(가정) 뒤 '오늘' 때문에 weather → retrieve → generate, '안녕?' 은 classify=기타 → 바로 generate.

| 질문 | 입구 분기 | 결과 |
|---|---|---|
| 오늘 날씨 어때? | weather_only | 현재 기온 안내 (LLM 없음) |
| 날씨 추운데 패딩 필요해? | weather_only | 📝 옷 질문인데 '패딩' 이 코디 단서 목록에 없어 날씨만 답함 |
| 내일 비 와? | weather_only | 📝 '내일' 이어도 **현재** 날씨 조회 |
| 오늘 뭐 입지? | classify | 코디로 분류되면 날씨 조회 후 검색 |

- 사이즈 규칙 : '허리 80cm' 의 80 을 키로 잘못 읽지 않고, 성별이 없으면 `size_missing=['성별']` 로 되묻고, 선택한 성별과 질문의 성별이 다르면 확인 질문을 돌려준다
- 📝 '키 170 몸무게 65' 처럼 **단위를 빼면** 아무것도 뽑지 못한다 · `answer_question()` 은 맨 앞에서 키를 검사해 LLM 이 필요 없는 날씨 질문도 키 없이는 실패한다
- 📝 실행 중 Open-Meteo 가 **`429 하루 한도 초과`** · 타임아웃을 돌려줬다 — 앱 머리말은 10분 캐시하지만 `rag.py` 의 날씨 노드는 질문마다 호출 · 재시도 없음

---

## 5. Streamlit 앱 — 키가 없으면?

![앱 화면 애니메이션](./lecture/images/anim_05_app_mock_mode.gif)

🎬 `rag.py` 를 못 불러오게 한 사본으로 실제 앱을 띄워 찍은 화면 — mock 안내 → '겨울 면접 뭐 입지?' → mock 답변 + 실제 날씨(Open-Meteo 3.7도) → 코디 카드(다른 스타일 · 다른 코디 보기) → 아이템별 이유 · 쇼핑 링크 · 세탁 · 참고 자료. 이미지 생성은 키가 없어 '사진을 불러오지 못했습니다'.

<img src="./lecture/images/outfit_generated_example.jpg" width="260" alt="앱이 생성한 코디 이미지 예시"> ← 키가 있을 때 앱이 만든 코디 착장 이미지 (팀 캐시에서 1장, 축소)

- **📝 README 5절 · `app.py` 첫 주석 고치기** — '`.env` 키 누락이면 mock 모드' · '호출 중 예외가 나면 mock 으로 전환' 은 실제와 다르다. AppTest 로 확인하니 **키가 없어도 `rag.py` import 는 성공**해서 mock 안내 없이 '답변을 만드는 중 문제가 발생했습니다' + `오류 상세 (개발자용)`(`RuntimeError: OPENAI_API_KEY가 설정되지 않았습니다`)가 나온다. mock 은 **import 자체가 실패할 때만** 켜진다
- 📝 mock 모드에서도 머리말 배지가 `Qdrant RAG · gpt-6-luna` 로 나온다 · `outfit_image.py` 의 설명(gpt-image-1 low → dall-e-3)과 코드(gpt-image-1 medium → gpt-image-2 → dall-e-3)가 다르다

---

## 정리

| 부분 | 잘 된 점 | 고칠 점 (📝) |
|---|---|---|
| 데이터 | 출처 대장(175건) · 이용 근거 확인 상태 기록 | 블로그 73% · 중복 청크 49쌍 |
| 전처리 | 잡음 제거 규칙 · 표는 통째로 · 결정적 · 테스트 18개 | RAG 규칙 함수 테스트 없음 |
| 벡터 DB | 평평한 payload 를 읽는 전용 클래스 · 카테고리 · 성별 · 브랜드 필터 | 공식 7건이 이 폴더 DB 에 없음 · 재구축 시 사라짐 |
| LangGraph | 날씨 질문 지름길 · 일반 지식 차단(교환·환불 · 사이즈) · 개인정보 마스킹 | 옷 이름 단서 누락 · '내일' 처리 · 단위 없는 키/몸무게 |
| 앱 | 키 마스킹 · 날씨 10분 캐시 · import 실패 시 mock 으로 화면 유지 | README/주석의 mock 설명 · mock 배지 |

---

## 🔁 복습

**확인한 내용 · 고칠 점 (팀 코드는 수정하지 않음)**
- [x] `docs/workflow.md` '2,235 → 2,242건' → 이 폴더 `qdrant_db` 는 2,235건 · 공식 자료 0건 (`_search_official_returns` 빈 결과)
- [x] `build_db_qdrant.py` → 컬렉션 삭제 후 `chunks.jsonl` 만 적재 — 공식 7건이 다시 사라짐
- [x] `README.md` 5절 'mock 안내가 보이면 import 실패 (예: `.env` 키 누락)' → 키 누락은 import 실패가 아니라 호출 오류 (AppTest 로 확인)
- [x] `app.py` 첫 주석 '호출 중 예외가 나면 mock 으로 전환' → 예외는 오류 안내, mock 은 import 실패 때만
- [x] `rag.py` 코디 단서 목록 → '패딩 · 반팔' 같은 옷 이름이 없어 옷 질문이 날씨 전용으로 빠짐
- [x] `rag.py` / `weather.py` → '내일 비 와?' 에 현재 날씨 · 날씨 노드에 캐시 · 재시도 없음 (실행 중 429)
- [x] `rag._extract_body` → 단위 없는 '키 170 몸무게 65' 미인식
- [x] `rag.answer_question` → 날씨 전용 질문도 맨 앞 키 검사로 실패
- [x] `outfit_image.py` 설명 → 실제 모델 순서 · 품질과 다름
- [x] 데이터 → 블로그 73% · 본문 중복 49쌍

**직접 해본 것**
- 팀 폴더의 코드 · 문서 · 데이터 전체를 읽고 파일별 역할 · 줄 수 정리
- 출처 대장 분석 · 청크 통계 · 겹침 확인 · 전처리 재실행 비교 · pytest
- Qdrant 로컬 DB 를 사본으로 열어 구조 · 유사도 행렬 · 저장된 벡터 검색 · PCA 지도 · 공식 자료 · 중복 확인
- LangGraph 그래프 그림(mmdc) · 날씨 질문 그래프 실제 실행 · 분기 · 사이즈 · 안전장치 규칙 함수 시험
- Streamlit `AppTest` 로 키 없음 / mock 두 경우 실행 · Playwright 로 앱 화면 캡처
- `FuncAnimation` · Pillow 로 파이프라인 · 청크 길이 · 벡터 지도 · 그래프 경로 · 앱 화면 애니메이션

**막혔던 부분 / 질문**
- [ ] 공식 7건이 적재된 DB 는 어느 폴더에 있나 — UI 폴더 DB 를 최신으로 맞추고, 재구축 스크립트에 공식 자료 추가
- [ ] 키가 있을 때의 실제 답변 품질 — 교환 · 환불 질문에서 공식 자료가 있을 때 / 없을 때 비교 (⏳ API 키)
- [ ] 코디 단서를 키워드 목록 대신 classify 결과로 판단하면 비용 · 속도는 얼마나 늘까
- [ ] 수집 원문의 이용 근거 확인 — 공개 저장소에 올릴 수 있는 범위 정하기

📂 [수업 자료 폴더](./lecture/) · [복습 자료 폴더](./review/)

---

## 🔗 참고 링크

- [LangGraph — StateGraph · 조건 분기](https://langchain-ai.github.io/langgraph/concepts/low_level/) · [langchain-qdrant](https://python.langchain.com/docs/integrations/vectorstores/qdrant/)
- [Qdrant 로컬 모드 (Python client)](https://python-client.qdrant.tech/) · [Qdrant 필터링](https://qdrant.tech/documentation/concepts/filtering/)
- [OpenAI 임베딩 (text-embedding-3-small)](https://platform.openai.com/docs/guides/embeddings)
- [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing) · [Open-Meteo 날씨 API](https://open-meteo.com/en/docs)
- [전자상거래법 (국가법령정보센터)](https://www.law.go.kr/) · [소비자분쟁해결기준](https://www.law.go.kr/admRulInfoP.do?admRulSeq=2100000270136)
- 이전 : [Day 064 — 멀티모달 2일차](../2026-12-08/README.md)
