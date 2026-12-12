# 2026-12-11 팀 프로젝트 — 의류 코디 추천 챗봇(RAG) : 구조 · 데이터 · Qdrant · LangGraph · Streamlit 을 API 없이 확인

수업 대신 팀 프로젝트 날. 팀 폴더 `코디 추천 챗봇_UI_UX_v2/코디 추천 챗봇_UI_UX/코디 추천 챗봇` 의 파일을 모두 읽고, **OpenAI API 키 없이** 실행할 수 있는 부분을 실제로 돌려 확인했다.

| 파일 | 내용 |
|---|---|
| [`project/`](./project/) | 팀 원본 코드 · 문서 (수정하지 않음) — `app.py` · `launcher.py` · `앱실행.bat` · `src/` 14개 · `tests/` · `docs/workflow.md` · `README.md` · `requirements*.txt` · `.streamlit/config.toml` · 작은 데이터 파일(출처 대장 · TPO 가이드 · 공식 교환·환불 7건 · 보고서) |
| [`team_project_overview_data.ipynb`](./team_project_overview_data.ipynb) | 프로젝트 구조(파일별 줄 수 · 역할) → **출처 대장 분석(블로그 73%)** → 전처리 청크 2,235개 통계 · 겹침 확인 → 전처리 재실행 결과 비교 → pytest 18개 |
| [`qdrant_offline_search.ipynb`](./qdrant_offline_search.ipynb) | Qdrant 컬렉션 구조 → 카테고리 간 유사도 → **저장된 벡터로 검색**(필터 유무 비교) → PCA 2D 지도 → **빠진 공식 자료 7건** → 중복 청크 49쌍 → 새 질문 검색 코드(⏳) |
| [`rag_graph_app_offline.ipynb`](./rag_graph_app_offline.ipynb) | LangGraph 6노드 그림 → **날씨 질문은 그래프 전체를 키 없이 실행** → 입구 분기 표 → 사이즈 규칙(키 · 몸무게 · 둘레 · 성별) → 안전장치 → 날씨 모듈 → **Streamlit 앱을 AppTest 로 실행(키 없음 vs mock)** → 설명과 코드가 어긋난 곳 |
| [`images/`](./images/) | 🎬 시뮬레이션 애니메이션(GIF) 5개 (팀 폴더의 실제 숫자 · 벡터 · 분기 함수 · 앱 화면으로 그림) · 앱이 만든 코디 이미지 예시 1장 |

## 올리지 않은 것

| 파일 | 이유 |
|---|---|
| `.env` | OpenAI API 키 (값은 읽거나 출력하지 않았다) |
| `data/data_0*.txt` · `data/processed/chunks.jsonl` · `size_*.csv` | 블로그 · 뉴스 · 브랜드 사이트에서 수집한 제3자 글 — 팀 보고서에도 '이용 근거 확인 대기' 로 적혀 있음 |
| `qdrant_db/` | 벡터 DB (원문 청크가 payload 로 들어 있음 · 팀 `.gitignore` 대상) |
| `data/images/generated/` · `user_data/` · `__pycache__/` · `.pytest_cache/` | 캐시 · 개인 옷장 · 임시 파일 (팀 `.gitignore` 대상) |

그래서 데이터가 필요한 셀은 **팀 폴더에서만** 다시 실행된다. 노트의 출력은 팀 폴더 사본에서 실제로 실행한 결과다.

## 출력을 읽는 법

| 표시 | 뜻 |
|---|---|
| 표시 없음 | 팀 폴더 사본에서 실제로 실행한 셀 (API 키 없이 · CPU · 세 노트북 모두 오류 0) |
| `⏳` | OpenAI API 키가 필요해 실행하지 않은 셀 (임베딩으로 새 질문 검색) |
| `📝` | 고칠 점 · 확인이 필요한 점 (팀 코드 자체는 수정하지 않음) |

## 실행 방법
1. 팀 README 순서 : `py -m pip install -r requirements.txt` → `py -m pip install --no-deps -r requirements-extra.txt` (qdrant-client 1.20.0 유지)
2. 노트북의 `project/` 자리에 팀 폴더(데이터 · `qdrant_db` 포함)를 두고 위에서부터 실행
3. 정리 환경 : `qdrant-client 1.20.0` · `langchain-qdrant 1.2.0` · `langgraph 1.2` · `streamlit 1.64.0` · Python 3.13

## 결과 요약
| 확인 | 결과 |
|---|---|
| 코드 규모 | 파이썬 6,757줄 — `rag.py` 2,094줄(31%) · `app.py` 1,354줄 · `preprocess.py` 948줄 |
| 출처 대장 | 175건 중 블로그 127건(73%) · 법령 · 소비자원 · 공공데이터 등 공식 자료는 일부 |
| 전처리 | 청크 2,235개 (text 1,729 · 사이즈표 496 · TPO 10) · text 는 모두 500자 이하 · 이웃 청크 95% 가 겹침 확인 · 다시 실행해도 2,235개 모두 같음 · 테스트 18개 통과 |
| Qdrant | 2,235개 · 1,536차원 · 코사인 · 같은 카테고리 평균 유사도 0.46 vs 다른 카테고리 0.30 |
| 저장된 벡터 검색 | '니트 세탁' 벡터 → 상위 5개 모두 세탁·보관(0.81~0.75) · 교환·환불 필터 시 '의류 환불' 0.53 |
| 📝 공식 자료 | 문서에는 2,242건(공식 7건 추가)이지만 **이 폴더 DB 는 2,235건 · 공식 0건** → 공식 검색 항상 빈 결과 · 재구축 스크립트도 공식 7건을 넣지 않음 |
| 📝 중복 | 본문이 같은 청크 49쌍(98개 · 4.4%) |
| LangGraph | 6노드 · 조건 분기 5개 · 날씨 질문은 `condense → weather_only` 로 LLM 없이 실제 실행 |
| 📝 입구 분기 | '날씨 추운데 패딩 필요해?' · '반팔 괜찮아?' 도 날씨만 답함 · '내일 비 와?' 는 현재 날씨 |
| 사이즈 규칙 | '허리 80cm' 를 키로 오인하지 않음 · 성별 충돌 시 되묻기 · 📝 단위 없는 '키 170 몸무게 65' 는 못 뽑음 |
| 📝 앱 | 키가 없으면 mock 이 아니라 오류 안내 (README · 앱 첫 주석과 다름) · mock 은 `rag.py` import 실패 때만 |
| 📝 날씨 API | 실행 중 Open-Meteo `429 하루 한도 초과` · 타임아웃 발생 — `rag.py` 쪽은 캐시 · 재시도 없음 |
