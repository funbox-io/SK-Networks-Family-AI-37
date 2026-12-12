# 의류 코디 추천 챗봇 (RAG)

교환·환불 / 세탁·보관 / 사이즈가이드 / 체형별코디 / 상황별코디에 대한 질문에
미리 구축한 벡터 DB(Chroma 또는 Qdrant)를 검색해서 답변하는 RAG 챗봇입니다.

## 1. 설치

**패키지 설치는 두 단계로 나눠서 진행해야 합니다.** `langchain-qdrant`가
`qdrant-client<1.16.0`을 요구하는데, 이 프로젝트의 `qdrant_db`는
`qdrant-client==1.20.0`으로 만들어져서 그보다 낮은 버전으로는 읽을 수 없습니다
(직접 확인함). 두 패키지를 같은 `pip install` 명령에 같이 넣으면 pip가 버전
충돌로 설치를 거부하므로, 아래처럼 **반드시 순서대로** 설치하세요.

```powershell
py -m pip install -r requirements.txt
py -m pip install --no-deps -r requirements-extra.txt
```

- 1번째 명령: openai, chromadb, qdrant-client(1.20.0), langchain 계열, streamlit, requests, streamlit-js-eval 등 대부분을 설치합니다.
- 2번째 명령: `langchain-qdrant`만 **의존성 재설치 없이(`--no-deps`)** 설치합니다. 이렇게 하면 pip가 `qdrant-client`를 1.15.x로 다시 깔려고 시도하지 않습니다.
- 설치 후 `py -m pip show qdrant-client`로 버전이 **1.20.0**인지 꼭 확인하세요. 만약 다른 패키지를 설치하다가 qdrant-client가 다시 낮은 버전으로 바뀌었다면 `py -m pip install "qdrant-client==1.20.0"`으로 다시 올려주세요.

## 2. `.env` 설정

프로젝트 루트에 `.env` 파일을 만들고 OpenAI API 키를 넣습니다 (`.env.example` 참고).

```
OPENAI_API_KEY=sk-...
```

## 3. 벡터 DB 구축

전처리된 `data/processed/chunks.jsonl`을 임베딩해서 벡터 DB를 만듭니다. 둘 중
하나만 있어도 되지만, 둘 다 만들어두면 `src/config.py`의 `VECTOR_DB` 값으로
전환해서 쓸 수 있습니다.

```powershell
py src\build_db.py          # Chroma -> chroma_db/ 생성
py src\build_db_qdrant.py   # Qdrant -> qdrant_db/ 생성
```

- 기본값은 `src/config.py`의 `VECTOR_DB = "qdrant"` 입니다 (Qdrant로 정상 동작 확인됨).
- Chroma는 현재 알려진 이슈가 있습니다: **4. 알려진 이슈** 참고.

## 4. 알려진 이슈: Chroma를 새 프로세스에서 열면 에러가 날 수 있음

`chromadb==1.5.9`에는 특정 상황에서 컬렉션을 다시 열 때(특히 임베딩 개수가
1000개를 넘는 경우) 아래 에러가 나는 알려진 버그가 있습니다
([chroma-core/chroma#7090](https://github.com/chroma-core/chroma/issues/7090),
[#7946](https://github.com/chroma-core/chroma/issues/7946)):

```
chromadb.errors.InternalError: Error executing plan: Error sending backfill request to compactor:
Error constructing hnsw segment reader: Error creating hnsw segment reader: Error loading hnsw index
```

- 이 프로젝트의 `chroma_db`(2,235개 임베딩)에서도 동일한 에러가 재현됩니다.
- 한글 경로, Downloads 폴더 위치, 배치 저장 방식, `close()` 호출 여부 등을 바꿔가며
  테스트해봤지만 재현 조건을 정확히 특정하지는 못했습니다(비결정적인 것으로 보입니다).
  위 GitHub 이슈에 보고된 것과 증상이 일치하는 "알려진 chromadb 자체 버그"로 판단됩니다.
- **그래서 기본 벡터 DB는 Qdrant로 맞춰져 있습니다.** Chroma를 쓰고 싶다면
  `chroma_db`를 지우고 `py src\build_db.py`를 다시 실행해서 새로 만들어보세요
  (같은 프로세스 안에서는 정상 동작하는 걸 여러 번 확인했습니다. 문제는 그
  프로세스가 끝난 뒤 다른 프로세스에서 다시 열 때만 발생합니다).

## 5. 실행

```powershell
py -m streamlit run app.py
```

사이드바에 "⚠️ 현재 mock 답변 모드입니다"라는 안내가 보이면 `src/rag.py` import가
실패했다는 뜻입니다(예: `.env` 키 누락, 패키지 설치 누락). 안내 문구의 에러
메시지를 확인하세요.
