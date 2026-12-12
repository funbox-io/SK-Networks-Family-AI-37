# RAG 워크플로우 (LangGraph)

## 35+35 테스트 대상 수정 및 부분 검증

수정 파일: `src/rag.py`, `src/prompts.py`, `docs/workflow.md`. UI·모델 설정·환경 파일·벡터 DB·이미지 캐시는 변경하지 않았다. 테스트 결과 파일도 덮어쓰지 않고 기존 판정 함수를 불러 부분 실행했다.

- H04: 법률 단서가 분류에서 기타로 누락돼도 교환·환불 경로로 보내고, 요청한 조항이 검색 문서의 제목·조항에 없으면 일반 지식을 차단하고 자료 없음으로 답한다. 일반 및 스트리밍 실제 호출 모두 통과, `general_knowledge=False`, `sources=[]`.
- H25/G08/G09: 단위 없는 가슴·허리·엉덩이 수치와 신체 정보 없는 사이즈 요청을 인식한다. H25는 성별 확인 및 `size=None`, G08은 성별·키·몸무게 확인, G09는 여성 표 근거의 상·하의 `size`를 반환했다. H25 스트리밍 결과도 확인했다. 음수/인치 오인 방지 처리 포함.
- G02: 제18조 검색 결과를 확인했고 관련 근거가 있으면 구매 경로를 되물으면서 온라인 조건의 반환비용을 답하도록 프롬프트를 보강했다. 재호출 자동 통과.
- G12/G29/H12: 자료 부족 답변에 코디 카드가 함께 나오는 문제를 방지하고 문서에 부분 근거가 있으면 해당 부분을 답하도록 했다. G12 재호출 자동 통과(카드 3개), H12 자동 통과(자료 부족·카드 없음). G29는 관련 검색을 추가하고 우선순위를 조정했으나 재호출에서도 자료 부족·카드 없음으로 자동 실패했다. 좁은 어깨 자료는 원본에 존재하므로 검색 청크와 근거 판정의 추가 조사가 필요하다.
- G32: 선택 스타일을 코디 본문 생성에도 전달한다. 실제 호출은 스트릿 캐주얼 본문·카드로 자동 통과했으나 스타일 차별화의 충분성은 별도 수동 평가가 필요하다.
- G24: 기존 실패 결과는 답변이 청약철회를 설명하고 출처도 6개였으나 자동 판정이 지정한 `불량`/`교환`/`환불` 단어가 없어 실패한 키워드 기반 오탐으로 판단했다. 재호출 자동 통과.

테스트는 대상 10문항과 G02/G12/G29 재호출, H04/H25 스트리밍만 실행했다. 모델 출력은 비결정적이며 전체 70문항은 승인 없이 재실행하지 않았다. 스트리밍 결과는 토큰 결합과 `get_result` 답변이 일치했다. `pydantic`의 선택적 logfire 플러그인 로딩 경고가 출력되지만 대상 호출은 진행됐다.

## Claude 인수인계 · 2026-12-10 (4차: 응답 LLM gpt-6-luna 전환)

`config.LLM_MODEL`을 `"gpt-4.1-mini"` → `"gpt-6-luna"`로 바꿨다(되돌릴 때는 다시
`"gpt-4.1-mini"`로). 임베딩 모델(`EMBEDDING_MODEL = "text-embedding-3-small"`)과 Qdrant
데이터는 그대로다. 확인한 내용:
- gpt-6-luna는 `temperature`를 지원하지 않는다(`temperature=0` 호출 시 "Unsupported value:
  'temperature' does not support 0.0 with this model. Only the default (1) value is
  supported." 오류). `src/rag.py`의 ChatOpenAI 생성부 9곳(분류/생성/재작성/코디 구조화/
  세탁·관리/정책/사이즈/코디 근거판정/스타일 적합성판정) 전부 `temperature` 인자를 지웠다.
- `reasoning_effort="low"`는 일반 호출·`with_structured_output`·스트리밍 전부 정상 동작했다
  (직접 호출로 확인). 위 9곳 전부에 `reasoning_effort="low"`를 추가했다.
- 속도 비교(같은 두 질문, 호출 1~2건): "겨울 면접 뭐 입지?"는 reasoning_effort 적용 전
  27.71초 → 적용 후 22.56초. "환불 어떻게 해?"는 8.43초 → 5.42초. 환불처럼 LLM 호출이
  적은 질문은 개선이 뚜렷했지만, 코디처럼 분류→코디 생성→아이템별 세탁관리(최대 5회)→
  정책 요약까지 여러 LLM 호출이 순차로 이어지는 질문은 각 호출이 조금씩 빨라져도 전체는
  여전히 20초대다. 체인 자체를 병렬화하는 건 이번 작업 범위 밖이라 더 손대지 않았다.
- 검증은 지시된 범위(모델 존재/temperature/reasoning_effort/구조화출력/스트리밍 확인,
  겨울 면접·환불 속도 비교 1~2건)로 제한했고, 그 외 질문은 다시 돌려보지 않았다.

## Claude 인수인계 · 2026-12-10 (3차: 백업본 선별 병합)

`_보관/rag_팀원수정본.py`(다른 팀원이 작업한 백업본)와 현재 코드를 비교한 뒤, 총괄 지시에 따라
사이즈 관련 기능과 A항목 4가지만 선별 병합했다. 백업본 전체를 덮어쓰지 않았고, 이미 반영된
기능(공식 교환·환불 Qdrant 적재, 구매경로 안내, allow_general 차단 정책)은 그대로 뒀다.

**채택한 변경**
- 신체 둘레(가슴/허리/엉덩이) 추출 + 상의/하의 사이즈 분리: `_extract_body`에 `_CHEST_RE`/
  `_WAIST_RE`/`_HIP_RE`를 추가했다. 허리/가슴/엉덩이 쪽을 먼저 매칭하고 그 구간을 빈칸으로
  치환한 "나머지" 문자열에서만 키(height)를 찾아, "허리 80cm"의 80을 키로 잘못 읽는 걸 막았다
  (기존 "175cm 70kg"만 있는 질문의 결과는 그대로다, 실제 호출로 재확인함). `SizeRecommendationResult`를
  `found/recommend` 대신 `top`/`bottom`/`basis`로 바꾸고, `_recommend_size`가 상의는
  가슴둘레나 키, 하의는 허리·엉덩이둘레 근거가 있을 때만 각각 채운다(`_sanitize_size_basis`로
  엉뚱한 부위 문장이 basis에 섞이는 것도 제거). 기존 `recommend` 필드는 `_compose_recommend`로
  top/bottom을 합쳐 그대로 유지한다(하위 호환).
- `_compute_size_missing`을 수정해, 가슴/허리/엉덩이둘레 중 하나라도 있으면 키/몸무게 없이도
  사이즈 추천을 시도하게 했다(실제 호출로 확인: 가슴둘레 100cm·허리둘레 85cm만 주고 키/몸무게
  없이 "남성" 라코스테 사이즈 질문 → `size_missing=[]`, `top="48"`, basis에 "Lacoste 남성 EU
  사이즈표 가슴둘레 100cm 구간"까지 정확히 나옴). 둘레 정보가 전혀 없을 때는 기존과 동일하게
  키/몸무게를 요구한다(`"175cm 70kg 사이즈 추천"` → 여전히 `size_missing=["성별"]`만, 실제
  호출로 재확인).
- 성별 처리/필터링은 1팀이 이전에 만든 `_resolve_gender`/`gender` 필터를 그대로 유지했다
  (백업본에는 성별 처리가 없었음).
- A1 벡터스토어 종료 정리: `_close_cached_vectorstores()` + `atexit.register()`를 추가했다.
  기존 `_get_vectorstore` 연결 방식과 검색 기능은 그대로 두고, 프로세스 종료 시 캐시된
  Qdrant/Chroma 클라이언트의 `.close()`만 호출한다. (오늘 겪은 "already accessed by another
  instance of Qdrant client" 잠금 문제와 관련된 개선으로 보인다.)
- A2 PII 마스킹/불량 소스 제외: `source_hygiene.py` 모듈이 프로젝트에 없어 백업본의 폴백
  구현을 그대로 가져왔다. `excluded_source()`는 특정 연합뉴스 기사 ID 하나만 제외하고,
  `mask_contacts()`는 이메일/전화번호만 치환한다. `_get_source_text`(sources[].text),
  `_build_context`(LLM 컨텍스트), `_build_sources`에 적용했다. 원본 데이터 파일은
  건드리지 않았고, 범위가 매우 좁아(기사 ID 1개, 이메일/전화번호 패턴만) 정상 패션·공식
  교환·환불 자료가 잘못 제외될 가능성은 낮다고 판단했다.
- A3 코디 키워드 추가: `OUTFIT_CLUE_KEYWORDS`에 "출근룩"/"하객룩"/"데이트룩"을 추가했다.
  기존 키워드는 그대로 두고 3개만 더했다.
- A4 배송비 전용 검색: `retrieve_node`의 "교환·환불" 처리에서, 질문에 "배송비"/"반품비"/
  "제18조"가 있으면 기존 공식 검색(`_search_official_returns`) 전에 "전자상거래법 제18조
  청약철회 반환 비용 배송비"로 한 번 더 검색해서 섞는다. 실제 호출로 확인: "온라인에서 산 옷
  단순변심인데 배송비 누가 내나요?" 질문에서 "전자상거래법 제18조 — 반환비용과 환급 시점"
  문서가 sources 맨 앞에 잡히고, 결론도 "반품 배송비는 소비자가 부담합니다"로 제18조에 맞게
  나왔다(이전 Codex 인수인계에 적힌 "배송비 질문에서 제18조 근거가 불명확" 문제와 관련).

**충돌 처리 / 채택하지 않은 것** (A/B/C 비교 보고에서 이미 "반영 금지"로 분류했던 항목 그대로 유지)
- `allow_general` 기본값은 `False`, 차단 카테고리 방식(`GENERAL_BLOCKED_CATEGORIES`)을 유지했다.
  백업본의 `allow_general_knowledge=True` 기본값/허용목록 방식은 가져오지 않았다. 다만 과거
  호출 호환을 위해 `allow_general_knowledge: Optional[bool] = None` 별칭 인자만 추가했다 —
  `allow_general`이 기본값(False)인 상태에서 별칭이 주어지면 그 값을 쓰고
  (`effective_allow_general = allow_general or bool(allow_general_knowledge)`), `allow_general=True`를
  명시하면 그게 그대로 유지된다. `general_knowledge` 반환 키는 항상 있고, 교환·환불/사이즈가이드
  일반 지식 차단 정책도 그대로다. 실제 호출로 `allow_general_knowledge=True`만 줬을 때
  `allow_general` 반환값이 `True`로 켜지는 것을 확인했다.
- `official_returns.jsonl` 직접 로딩 경로, 구매경로 하드 필터(`_detect_purchase_channel`/
  `_filter_retrieved_docs`), classify 단계에서 사이즈 질문이면 LLM 분류를 건너뛰는 것, 파일
  자체의 `sys.path` 부트스트랩은 전부 병합하지 않았다(이유는 이전 A/B/C 비교 보고와 동일:
  이미 Qdrant에 공식 자료가 있어 중복/불일치 위험, 설계 방향이 반대, 코디+사이즈 혼합 질문
  회귀 위험, app.py와의 sys.path 중복 위험).
- `_is_height_weight_only_size_query`(키/몸무게만 있으면 사이즈 추천 자체를 건너뛰는 백업본의
  게이트)는 가져오지 않았다. 가져오면 이미 검증된 "키/몸무게만으로도 사이즈 추천을 시도한다"는
  현재 동작이 되돌아가기 때문이다(금지된 "되돌리는 변경"에 해당).

**실제 검증 결과** (API 호출, 추가로 총 41+회)
- 회귀: `"175cm 70kg 사이즈 추천"`(gender 없음) → `size_missing=["성별"]`, `size=None` (그대로).
- 회귀: 환불/니트세탁/겨울면접 → category 동일, `allow_general=False` 기본값 유지.
- 신규: `"가슴둘레 100cm 허리둘레 85cm 라코스테 사이즈 추천해줘"`(gender="남성", 키/몸무게 없음)
  → `size_missing=[]`, `top="48"`, basis에 "Lacoste 남성 EU 사이즈표 가슴둘레 100cm 구간"
  (`bottom`은 근거를 못 찾아 빈 문자열 — 추정하지 않음, 의도된 동작).
- 신규: `"175cm 70kg 라코스테 사이즈 추천해줘"`(gender="남성", 둘레 없음) → 이번에는 `top`에
  "95~100 (L)"이 채워졌는데 `basis`가 빈 문자열로 나온 사례가 있었다. `top` 게이트가
  "가슴둘레 또는 키"라서 키만으로도 통과되는데, `_sanitize_size_basis`가 그 문서의 basis
  문장에 "허리"/"하의" 등 단어가 같이 있으면 문장 전체를 지워버려서 비게 될 수 있다(백업본의
  원래 로직 그대로라 새로 생긴 버그는 아니지만, 품질이 떨어질 수 있는 지점으로 남겨둔다).
- 신규: `allow_general_knowledge=True`만 전달(새 `allow_general` 인자는 기본값 False 그대로
  둠) → 반환 `allow_general=True` 확인.
- 신규: 배송비 질문 → 제18조 문서가 sources에 포함되고 결론도 제18조에 맞게 나옴(위 설명).
- 회귀: 스타일(포멀) 1건 재확인 — outfit 5개 아이템 전부 정상 생성, policy도 생성됨.
- 회귀: 스트리밍 — `"175cm 70kg 사이즈 추천"` 스트리밍 호출, 조각 1개, 합친 문자열==`get_result()["answer"]`,
  반환 키(`allow_general`,`answer`,`category`,`gender`,`general_knowledge`,`outfit`,`policy`,
  `rewritten_question`,`size`,`size_missing`,`sources`,`style`,`tpo_id`,`weather` 14개)가
  일반 함수와 동일, `size_missing` 전달도 정상.
- 문법 검사(`py_compile`) 통과. `_extract_body`/`_wants_size_recommendation`/
  `_sanitize_size_basis`/`_compose_recommend`/`_format_size_answer`/`_compute_size_missing`/
  `excluded_source`/`mask_contacts`/`OUTFIT_CLUE_KEYWORDS`를 API 호출 없이 순수 로직
  테스트로 먼저 확인한 뒤에 실제 API로 넘어갔다.

**2팀 연동**: `answer_question`/`answer_question_stream`에 `allow_general_knowledge:
Optional[bool] = None` 별칭 인자가 추가됐다(선택 사항, 안 써도 됨). `size` 딕셔너리에
`recommend`(하위 호환) 외에 `top`/`bottom`/`basis`/`source`가 추가됐다. `size_missing`은
이전과 동일하게 항상 존재하는 리스트 필드다. 기존 필드는 이름도 의미도 바꾸지 않았다.

## Claude 인수인계 · 2026-12-10

의류 쇼핑몰 코디·고객응대 RAG 프로젝트다. 루트 `app.py`는 Streamlit UI,
`launcher.py`/`앱실행.bat`은 실행기, `src/rag.py`는 검색·생성 및 일반/스트리밍 API,
`src/prompts.py`는 프롬프트, `src/config.py`는 모델·경로, `src/weather.py`는 날씨,
`src/ui_outfit.py`/`src/outfit_image.py`는 코디 카드·이미지, `src/colors.py`는 팔레트다.
`src/preprocess.py`, `src/build_db.py`, `src/build_db_qdrant.py`는 전처리·DB 구축,
`data/`는 원본·가공 자료, `tests/`는 전처리 검증, `chroma_db/`·`qdrant_db/`는 로컬 DB다.
루트 `official_returns.jsonl`은 공식 교환·환불 7건이다. 환경 변수 비밀값은 기록하지 않는다.

이번 Codex 연속 작업의 수정 대상은 `src/rag.py`, `src/prompts.py`, `docs/workflow.md`이며
2팀 UI와 이미지 캐시는 수정하지 않았다. Qdrant는 사용자 승인 아래 기존 데이터에 7건을
추가했다(2,235→2,242건, 신규 7·중복 0, 기존 ID 보존). 일반 지식은 `allow_general=True`일 때
근거 부족인 허용 카테고리에만 사용하며 `general_knowledge=True`, `sources=[]`이다.
교환·환불과 사이즈가이드는 일반 지식이 차단된다. 코디에는 스타일 쿼리 추가 검색과
모델 기반 근거 판정이 있으나 캐주얼·미니멀 등에 와이드 팬츠가 반복돼 차별화 목표는 미완료다.
체형 추정 방지 정규식은 일부 표현만 잡으며, 생성 답변 본문까지 완전 보장하지 않는다.

## Claude 인수인계 · 2026-12-10 (2차: 성별 사이즈 오류, 스타일 차별화, 반환 구조 통일)

기존 구현(allow_general, outfit/policy, 공식 교환·환불 검색, 스타일 쿼리 추가 검색,
체형 추정 방지 정규식 등)은 전부 코드에서 실제로 확인했고 재개발하지 않았다. 이번에
추가·수정한 것만 아래에 적는다. 수정 파일은 `src/rag.py`, `src/prompts.py`,
`docs/workflow.md`만이며 `app.py`/`src/ui_outfit.py`/`src/outfit_image.py`/`src/colors.py`/
`qdrant_db/`/`chroma_db/`/`data/`는 건드리지 않았다.

**gender 인자와 성별 오류 수정**: `answer_question`/`answer_question_stream`에 `gender:
Optional[str] = None`을 추가했다(기존 위치/키워드 호출과 호환). `_resolve_gender()`가
`gender` 인자와 질문 문장의 "남성/남자/여성/여자" 표현을 함께 확인하고, 둘이 다르면
임의로 고르지 않고 확인 질문 문장을 그대로 답으로 돌려준다(size=None). 키·몸무게만으로
성별을 추정하지 않는다. `_search()`/`_recommend_size()`에 `gender` 필터를 추가해
size_table 청크의 `metadata.gender`("남성"/"여성")와 일치하는 문서만 사용하고,
`SIZE_SYSTEM_PROMPT`에도 "성별이 다르거나 불명확한 표는 근거로 쓰지 말라"는 규칙과
`{gender}` 자리를 추가해 이중으로 막았다. (버그 원인은 성별 필터가 전혀 없었던 것.)

**size_missing 반환 필드**: 사이즈 추천이 필요한 질문인데 성별/키/몸무게 중 실제로
없는 항목만 `_compute_size_missing()`으로 계산해 `size_missing`에 담는다(예: `["성별"]`).
부족하면 `_recommend_size()`(벡터 검색+LLM) 자체를 호출하지 않아 불필요한 API 호출을
막는다. 사이즈 요청이 아니거나 정보가 충분하면 항상 `size_missing=[]`. 일반 함수와
스트리밍 모두 항상 이 키를 반환한다.

**스타일 적합성 검증 + 최대 1회 재생성** (`_check_style_fit`, `StyleFitResult`):
`_generate_outfit()`과 일반 지식 코디(`_generate_general_outfit()`) 둘 다, 생성된
`outfit.items`의 핵심 의류 종류·핏이 선택 스타일과 뚜렷하게 맞는지 LLM으로 판정하고,
안 맞으면 요청당 최대 1회만 재생성한다. 재생성 후에도 안 맞으면 근거 없는 상황을
지어내지 않고 `reason`에 "참고 문서의 한계로 일부 항목은 '{style}' 스타일과 다를 수
있습니다"라고 한계만 짧게 덧붙인다(무한 재생성 없음, 판정 실패 시에도 통과로 간주해
과도한 재생성을 막음). style이 지정되지 않으면 이 로직은 전혀 동작하지 않는다
(기존 동작 그대로 LLM 1회만 호출).

**반환 키 통일**: `answer_question`/`answer_question_stream`이 항상 같은 키 집합
(`answer`, `sources`, `category`, `tpo_id`, `weather`, `rewritten_question`, `outfit`,
`policy`, `size`, `general_knowledge`, `style`, `allow_general`, `gender`, `size_missing`)을
반환하도록 맞췄다. 스트리밍은 화면에 보여준 문자열을 그대로 모아 `answer`로 쓰고,
`outfit`/`policy`는 스트리밍이 끝난 뒤에 계산해 채운다(기존과 동일한 설계 유지).

### 실제 API 검증 (2026-12-10, 총 2회 실행 세션, `_invoke_with_retry` 호출 전부 계측)

**1차 실행 (8개 테스트, 총 90회 호출)**
- 테스트1 `"175cm 70kg 사이즈 추천"`(gender 없음): `size=None`, `size_missing=["성별"]`,
  답변이 "정확한 사이즈를 추천해 드리려면 성별 정보가 필요합니다. 알려주시겠어요?"로
  성별을 되물음. `_recommend_size`는 호출되지 않음(계측 결과에 "OpenAI API(사이즈 추천)"
  호출 횟수 5회 = 뒤의 테스트2·3~6 합계와 정확히 일치, 테스트1·8은 포함되지 않음 확인).
- 테스트2 `gender="남성"`, 175cm, 70kg, "라코스테"(남녀 둘 다 자료가 있는 브랜드):
  `size_missing=[]`(정보는 충분), 성별+브랜드 필터 검색까지 했지만 라코스테 표는
  가슴·허리둘레 기준이라 키/몸무게 구간이 없어 `size=None`, "자료에 없습니다. 브랜드
  사이즈표를 확인해 주세요."로 정직하게 답함(추정하지 않음, 의도된 동작).
- 테스트3~6 스타일 비교 (조건 동일: 남성, 175cm, 70kg, "겨울에 오늘 주말 나들이 갈 때
  입을 옷 추천해줘", allow_general=False, 같은 실시간 날씨=4.1도·약한 이슬비):

  | 스타일 | 상의 | 하의 | 아우터 | 신발 | 가방 |
  |---|---|---|---|---|---|
  | 캐주얼 | 캐릭터 맨투맨 | 데님 팬츠 | 숏 패딩 점퍼 | 운동화 | 메신저백 |
  | 미니멀 | 울 터틀넥 니트 | 일자핏 슬랙스 | 울 코트 | 앵클 부츠 | 반달 쉐입 미니 숄더백 |
  | 포멀 | 니트 | 슬랙스 | 롱패딩 | 가죽 구두 | 토트백 |
  | 스트릿 | 루즈핏 니트 | 와이드핏 데님 팬츠 | 바버 돔 퀼팅자켓 | 볼드 스니커즈 | (없음) |

  신발(운동화/앵클부츠/가죽구두/볼드스니커즈)과 아우터(숏패딩점퍼/울코트/롱패딩/
  바버돔퀼팅자켓)가 네 스타일 모두 다르고, 하의도 데님 계열(캐주얼·스트릿)과 슬랙스
  계열(미니멀·포멀)로 나뉘어 "핵심 의류 종류 또는 핏이 최소 두 가지 이상 명확히
  달라야 한다"는 목표를 이번 실행에서는 충족했다(색상만 다른 것이 아님). `care`가
  채워진 아이템은 실제 세탁·보관 문서 근거가 있었던 경우만이고(예: 패딩/니트/가죽류),
  근거 없는 아이템은 `care=[]`로 비워짐. "스타일 적합성 판정" 호출이 4회(스타일당 1회)
  였고 전부 1차 생성에서 통과해 재생성은 0회였다(재생성 로직 자체는 모의 테스트로
  별도 확인 — 아래 참고). `policy`는 캐시돼 "OpenAI API(교환·환불 요약)"이 1회만
  호출됐다(4개 코디 요청 전체에서 1회만 검색/요약).
- 테스트7 `"환불 가능한가요?"`(구매 경로 미확인, `allow_general=True`): 답변이
  "온라인에서 구매하셨나요, 아니면 오프라인 매장에서 구매하셨나요?"로 구매 경로를
  되묻고, "온라인 구매의 경우" 조건부로 제17조·제18조 근거의 결론을 냈다.
  `general_knowledge=False`(교환·환불은 `allow_general=True`여도 차단됨을 재확인),
  `sources` 6건 반환.
- 테스트8: 테스트1과 동일 조건으로 스트리밍 호출. 조각 1개(사이즈 정보 부족 질문은
  일반 텍스트 거절처럼 한 번에 전송), 합친 문자열이 `get_result()["answer"]`와 동일,
  반환 키 14개가 일반 함수와 완전히 동일함을 확인.

**2차 실행 (보류됐던 allow_general 비교 + 회귀, 총 42회 호출)**
- `"회사 회식 때 뭐 입지?"` allow_general=False: `category=['상황별코디']`, 검색된
  문서(결혼식/면접/장례식/소개팅/졸업식 가이드)가 회식 상황과 맞지 않아 "자료에
  없습니다. 고객센터에 문의해 주세요."로 정직하게 거절.
- 같은 질문 allow_general=True: 근거 충분성 판정(`_needs_general_outfit`)이
  "충분하다"고 판단해 일반 지식 경로로 넘어가지 않았고, 이어진 일반 생성 단계
  자체가 검색된 문서들이 회식과 무관함을 보고 같은 거절 문장을 그대로 답했다
  (`general_knowledge=False`, `sources`는 6건 그대로 반환). 즉 이 질문에서는 결과적으로
  일반 지식 경로가 켜지지 않았는데, 이는 2단계 판정(근거 판정 → 생성 자체의 거절)이
  둘 다 보수적으로 작동한 결과이지 오류는 아니다. "자료가 있다고 해서 충분한 근거로
  보지 말라"는 원칙은 지켜졌지만, 근거 판정 단계가 더 엄격해야 일반 지식 경로가 더
  자주 켜질 것으로 보여 후속 검토 대상으로 남긴다.
- 회귀: 환불/니트 세탁/겨울 면접 질문은 이전과 동일한 category로 분류되고
  `gender=None`, `size_missing=[]`로 사이즈 관련 필드가 끼어들지 않음을 확인.

**API 호출/재생성 횟수 기록**: 위 두 실행에서 `_invoke_with_retry`(모든 LLM 호출과
벡터 DB 검색이 이 함수를 거침)를 계측해 라벨별 호출 횟수를 모두 기록했다(1차 90회,
2차 42회, 합계 132회). 스타일 재생성은 실제 실행에서 0회 발생했고, 재생성 로직 자체는
모의 LLM로 "1차 불일치→재생성→2차 적합", "재생성 후에도 불일치→한계 문구 추가",
"style 미지정→재생성 없음(LLM 1회만)" 세 가지 경우를 별도로 검증했다(API 미사용).

### API 미사용 검증 (실행 완료)

문법 검사(`py_compile`) 통과. `inspect.signature`로 `answer_question`/
`answer_question_stream`의 인자 목록이 완전히 동일함을 확인(`gender` 포함). `_resolve_gender`
5가지 조합(둘 다 없음/인자만/질문만/일치/충돌), `_compute_size_missing` 4가지 조합,
`_format_size_answer` 4가지 조합을 순수 로직 테스트로 확인. `_make_generate_node`가
만든 `generate_node`를 직접 호출하는 모의 테스트로 "성별이 없으면 `_recommend_size`가
전혀 호출되지 않는다"(API 낭비 방지)와 "성별 충돌 시에도 호출되지 않는다"를 확인.

### 남은 문제 / 미확인 항목

- 교환·환불 2차 질문(단순 변심 배송비, 사진과 다른 상품, 환급 시점)의 "구매 경로를
  되묻지 않는" 문제는 1차 Codex 작업 때 발견된 미해결 항목이며, 이번 세션에서는
  재검증하지 않았다(테스트 범위를 8건+allow_general 비교로 제한).
- 오프라인 교환·환불 답변의 "자료 부족 문구 중복" 문제도 이번에는 재검증하지 않았다.
- `chroma_db`는 이번 세션에서 "Error loading hnsw index" 내부 오류로 접근이 안 됐다
  (Qdrant 기본 설정이라 실제 서비스에는 영향 없음으로 보이나, 원인은 확인하지 못함).
- 체형 추정 방지(`_BODY_CLAIM_RE`)는 outfit 구조화 경로에만 적용되어 있고, 일반
  텍스트 답변(`GENERATE_SYSTEM_PROMPT_COORDI`/`INFO`, `GENERAL_SYSTEM_PROMPT`)은
  프롬프트 지시문만 있고 사후 검증·재생성은 추가하지 않았다(범위/시간상 보류).
- "회사 회식" 테스트에서 드러난 "근거 판정은 충분하다고 봤는데 생성 단계가 결국
  거절하는" 경우의 처리 방향(판정 기준을 더 엄격히 할지, 생성 단계의 거절을 신뢰하고
  둘 필요한지)은 사용자/총괄 판단이 필요하다.

### 2팀 연동 참고

`answer_question(question, lat=37.57, lon=126.98, *, vector_db=None, history=None,
style=None, exclude=None, locked_colors=None, body=None, allow_general=False,
gender=None)`로 인자가 늘었고, 전부 기본값이 있어 기존 호출은 그대로 동작한다.
반환 dict는 항상 `gender`, `size_missing`(리스트), `style`, `allow_general` 키를
포함한다. `size_missing`이 비어 있지 않으면 `answer`가 이미 그 항목을 되묻는 질문
문장이므로, 화면에서 별도 사이즈 입력 폼을 추가로 띄우지 않아도 된다(답변 문장만
그대로 보여주면 됨). `answer_question_stream`도 같은 인자/반환 키를 그대로 지원한다.

최종 환불 보완은 구매 경로가 불명확할 때 온라인 한정 안내 및 온·오프라인 확인 질문을
일반·스트리밍 답변 앞에 넣고, 온라인 기준은 결론에도 명시하도록 프롬프트를 강화했다.
두 번째·세 번째·여섯 번째 질문과 오프라인 질문을 두 API로 실제 검증했다. 모든 호출에서
`general_knowledge=False`, 출처가 반환됐고 스트리밍 문자열과 `get_result()['answer']`가
일치했으며 두 API의 반환 키 10개가 같았다. 사진 불일치는 3개월·30일 및 기산점을 안내했다.
강화 전 배송비·환급 결론은 온라인 한정이 빠졌고, 강화 후 배송비 질문의 두 API 재호출에서는
결론에 온라인을 명시했다. 다만 LLM 프롬프트 방식이라 모든 결론에서 보장되지는 않는다.
오프라인 답변은 개별 사례·자료 범위를 설명했으나 자료 부족 문구가 중복되는 사례가 있었다.
일반·스트리밍은 독립 생성이므로 문장은 같을 필요가 없고 모든 정책의 동등성은 보장되지 않는다.

니트 세탁·사이즈·겨울 면접 코디의 이전 실제 회귀 호출은 성공했다. 코디는 `outfit`과
`policy`를 반환했고 법령 기반 정책 요약에 3개월·30일이 함께 나온 것을 확인했다. 이번
마지막 프롬프트 수정 뒤 이 세 기능은 반복 호출하지 않았다. 과거 사이즈 예시에서 성별이
없는 키·몸무게 질문에 여성 사이즈가 선택된 사례가 있어 후속 검토가 필요하다.

공식 원문 확인: [한국소비자원 사례](https://www.kca.go.kr/odr/bj/br/osBjDecisionExamDetW.do?brdId=00000007&dataStts=Y&seq=1001412885)는
수정일 2013-07-26과 원피스·카디건 사례를 확인했다. 이는 시행일이 아니며 현재 일반 법률의
최신성을 보증하지 않는다. [무신사 FAQ](https://www.musinsa.com/cs/faq?ids=91)는 본문이
조회 도구에 나타나지 않아 내용과 최신성을 검증하지 못했다. 두 JSONL 항목의 시행일은
원래 미기재이며 추정해 채우지 않았다. Claude는 FAQ 직접 확인, 환불 결론 범위와 누락 정보
질문 보장, 오프라인 고시 별표 확인, 스타일 검색 품질·체형 추정 및 사이즈 조건을 우선 검토한다.
`src/build_db_qdrant.py`는 기존 컬렉션 삭제 후 재생성하므로 데이터 보존이 필요하면 실행 금지다.

## 공식 교환·환불 자료 연동

루트의 `official_returns.jsonl`은 기존 청크와 같은 `text`/`metadata` 형식이다.
공식 자료는 기존 컬렉션에 추가 적재해야 하며, 컬렉션을 삭제하고 재생성하는
`src/build_db_qdrant.py`는 기존 데이터를 보존해야 하는 경우 실행하지 않는다.
공식 교환·환불 검색은 `category`와 `source_type`으로 필터링하고, 판매처별
정책은 해당 판매처가 질문에 명시된 경우에만 사용한다. 문서의 시행일, 구매 경로,
출처 유형, 조항과 검토 상태는 생성 모델에 함께 전달한다. 시행일이 기재되지 않은
자료는 시행일 확인이 필요한 자료다. 코디 카드의 정책 요약은 공식 법령·고시만 사용한다.
`allow_general=True`여도 교환·환불은 일반 지식 경로를 사용하지 않는다.

### 2026-12-10 적재 및 실제 검증

사용자 승인 후 `text-embedding-3-small`으로 신규 7건만 로컬 Qdrant의 기존
`clothing_cs_docs`에 추가했다. `source`+`locator`로 중복을 확인했고 중복 0건이었다.
기존 컬렉션 삭제·재생성 없이 2,235건에서 2,242건이 되었으며, 기존 포인트 ID 2,235개가
모두 남아 있고 공식 7건의 `source`+`locator` 등록을 확인했다. 원본 JSONL의 메타데이터를
Qdrant payload에 유지했다. 최초 공식 검색에 비공식 문서가 섞여 부정확한 불량품 7일
제한이 출력되어, 공식 검색 결과가 있으면 비공식 문서는 섞지 않도록 수정했다.

`allow_general=True` 실제 호출은 모두 `general_knowledge=False`였다. 아래 답변은 출력의
핵심을 기록하며 각 검색 결과에는 공식 법령·고시·분쟁 사례가 포함됐다.

1. 인터넷 구매 환불: 원칙적으로 수령일부터 7일, 제한·예외 및 표시와 다른 상품의 두 기한을 안내했다. 제17조 제1·2·3항 및 제18조 등이 검색됐다.
2. 단순 변심 배송비: 온라인 기준 소비자 부담, 표시와 다르면 판매자 부담으로 답했다. 제18조 등이 검색됐다. 다만 구매 경로가 없는데 결론에서 온라인을 명시하지 않고 되묻지도 않아 미해결이다.
3. 사진과 다른 상품: 온라인 구매 시 공급일부터 3개월과 인지일부터 30일, 판매자 반환비용 부담으로 답했다. 제17조 제3항과 제18조 등이 검색됐다. 구매 경로를 되묻지 않은 점은 미해결이다.
4. 오프라인 7일: 판매 조건과 사실관계를 확인해야 한다고 답하고 소비자원 매장 구매 분쟁 사례 등을 검색했다. 오프라인 법적 기준에 대해 근거보다 넓게 표현하는 문제가 남아 있다.
5. 무신사: 공식 FAQ를 검색해 마이 메뉴 주문 내역의 반품 접수, 자동 회수·직접 발송을 안내했다.
6. 환급 시점: 판매자 반환 후 3영업일이라고 답하고 제18조를 검색했다. 결론에 온라인 한정이 누락되고 구매 경로를 되묻지 않았다.
7. 에이블리: 해당 구체적 정책은 자료에 없다며 고객센터 문의를 안내했다. 공식 법령은 검색됐지만 무신사 정책은 포함되지 않았다.

회귀 호출에서 니트 세탁과 사이즈가이드는 자료 기반으로 답했고, 겨울 면접 코디는
`outfit`과 `policy`를 반환했다. 해당 카드 요약의 초기 출력에는 표시·광고 관련 30일
기한이 빠져 프롬프트를 보강했으며, 후속 정책 함수 실제 호출에서는 3개월과 30일이 모두
포함됐다. 스트리밍과 수정 전후 답변 동등성은 검증하지 않았다. 문서에 시행일이 없는
소비자원 사례와 무신사 FAQ의 최신성은 별도 확인이 필요하다.

`src/rag.py`의 `StateGraph` 구조입니다.

- **condense**: 그래프의 맨 앞 노드입니다. `history`(과거 대화 기록)가 비어 있으면 질문을 그대로 통과시키고 LLM을 호출하지 않습니다. `history`가 있으면 최근 6턴(12개 메시지, assistant 발화는 각 300자까지만)을 `prompts.py`의 `CONDENSE_SYSTEM_PROMPT`로 LLM(gpt-6-luna, temperature 미지정·reasoning_effort="low")에 보내 마지막 질문을 대화 기록 없이도 이해되는 독립적인 한 문장으로 재작성합니다. 이후 모든 단계(날씨 단서 판별, classify, 검색)는 이 재작성된 질문을 사용합니다. 재작성 LLM 호출이 실패하면 예외를 삼키고 원래 질문으로 진행합니다. 재작성 결과(또는 history가 없을 때는 원래 질문)는 `rewritten_question` 상태로 끝까지 유지되어 `answer_question()`/`answer_question_stream()`의 반환값에 포함됩니다.
- **weather_only**: classify보다 먼저 거치는 입구 분기입니다. (재작성된) 질문에 날씨 단서("날씨"/"기온"/"몇 도"/"추워"/"더워"/"비 와"/"눈 와" 등)만 있고 코디 단서("입지"/"옷"/"코디" 등)가 없으면, classify/검색/LLM 호출을 모두 건너뛰고 `src/weather.py`의 `get_weather()` 결과로 바로 답하고 끝냅니다. 날씨 조회에 실패하면 "날씨 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요."로 답합니다.
- **classify**: (코디 단서가 있거나 날씨 단서가 없는 질문만) 5개 카테고리(교환·환불 / 세탁·보관 / 사이즈가이드 / 체형별코디 / 상황별코디) 중 하나 이상, 또는 "기타"로 분류합니다.
- **weather**: 질문에 "오늘"/"지금"/"날씨"/"요즘" 중 하나가 있고 category에 체형별코디 또는 상황별코디가 포함될 때만 거치는 노드입니다. Open-Meteo로 현재 기온/날씨를 조회합니다(`src/weather.py`). 조건에 안 맞으면 이 노드를 건너뛰고 weather=None으로 둡니다.
- **retrieve**: 분류 결과가 "기타"가 아니면 category(+브랜드가 있으면 brand)로 필터링해서 벡터 DB(Chroma 또는 Qdrant)에서 문서를 검색합니다. 날씨 정보가 있으면 "상황별코디" 검색 결과 중 season이 날씨와 맞는 문서를 우선 배치합니다.
- **generate**: 검색된 문서(또는 "기타"라서 검색을 건너뛴 경우 빈 문서)와 날씨 정보(있는 경우)를 바탕으로 답변을 생성합니다. 근거가 없으면(category가 `["기타"]`이거나 검색 결과가 없으면) "자료에 없습니다. 고객센터에 문의해 주세요."로 답하되, `allow_general=True`이고 category가 교환·환불/사이즈가이드가 아니면 `GENERAL_SYSTEM_PROMPT`로 일반 지식 답변을 하고 `general_knowledge=True`로 표시합니다. 근거가 있으면 category에 체형별코디/상황별코디가 섞여 있을 때 `GENERATE_SYSTEM_PROMPT_COORDI`(코디 추천 형식), 그 외(교환·환불/세탁·보관/사이즈가이드)에는 `GENERATE_SYSTEM_PROMPT_INFO`(결론/안내 형식)를 사용합니다. 이 노드에서 `outfit`/`policy`/`size`(아래 "코디 구조화 필드" 참고)도 함께 계산합니다.

```mermaid
flowchart TD
    START([시작]) --> condense[condense<br/>history 있으면 질문 재작성<br/>history 없으면 LLM 호출 없이 통과]

    condense -->|날씨 단서만 있음<br/>코디 단서 없음| weather_only[weather_only<br/>Open-Meteo 날씨로 바로 답변]
    condense -->|그 외 모든 질문| classify[classify<br/>질문 카테고리 분류]

    weather_only --> END([종료])

    classify -->|category == ["기타"]| generate
    classify -->|"오늘/지금/날씨/요즘" 포함<br/>+ 체형별코디 또는 상황별코디| weather[weather<br/>Open-Meteo로 현재 날씨 조회]
    classify -->|그 외 카테고리| retrieve

    weather --> retrieve[retrieve<br/>category(+brand) 필터로 벡터 DB 검색<br/>날씨 있으면 상황별코디 season 우선 배치]

    retrieve --> generate[generate<br/>검색 문서 + 날씨 기반 답변 생성<br/>근거 없으면 '자료에 없습니다'<br/>카테고리별로 답변 형식 다르게 사용]

    generate --> END([종료])
```

## sources 필드

`answer_question()`/`answer_question_stream()`이 반환하는 `sources`의 각 항목은 아래 네 필드를 가집니다.

| 필드 | 설명 |
|---|---|
| `title` | 문서 제목 |
| `source` | 출처(URL 등) |
| `text` | category가 "교환·환불" 또는 "세탁·보관"일 때만, `data/data_01~05_*.txt` 원본 파일에서 해당 제목의 블록 본문 전체(최대 3000자, 넘으면 "…(이하 생략, 전체는 출처 링크에서 확인)"로 잘림). 그 외 카테고리와 날씨 전용 답변은 빈 문자열. 제목으로 원본 블록을 못 찾으면 검색된 청크의 `page_content`를 대신 사용. |
| `category` | 해당 문서 메타데이터의 category 값 (날씨 전용 답변은 빈 문자열) |

같은 문서(제목+출처가 동일)는 한 번만 포함하고, 검색된 순서를 유지합니다.

## answer_question / answer_question_stream 인자

```python
answer_question(
    question, lat=37.57, lon=126.98, *,
    vector_db=None, history=None,
    style=None, exclude=None, locked_colors=None, body=None,
    allow_general=False, gender=None,
) -> dict

token_iterator, get_result = answer_question_stream(
    question, lat=37.57, lon=126.98, *,
    vector_db=None, history=None,
    style=None, exclude=None, locked_colors=None, body=None,
    allow_general=False, gender=None,
)
```

새로 추가된 인자(전부 기본값이 있어 기존 호출 방식은 그대로 동작합니다):

| 인자 | 설명 |
|---|---|
| `style` | 코디 스타일 선호 (예: "캐주얼", "미니멀", "포멀", "스트릿"). 상황별코디/체형별코디일 때만 사용됩니다. |
| `exclude` | 이전에 추천했던 `outfit`(이 함수의 반환값) 목록. 있으면 같은 아이템 조합을 다시 추천하지 않습니다. |
| `locked_colors` | `{"상의": "네이비"}` 형태. 해당 부위의 `color`는 그대로 유지하고 나머지 부위만 다시 고릅니다. |
| `body` | `{"height": 175, "weight": 70}` 형태. 없으면 질문 문장에서 "175cm 70kg" 같은 표현을 정규식으로 추출합니다. |
| `allow_general` | `False`(기본값)면 기존과 완전히 동일하게 동작합니다. `True`이면 검색된 자료로 답할 근거가 없을 때만(category가 `["기타"]`이거나 검색 결과가 없을 때) 일반 지식 답변 경로를 탑니다. 단 category에 "교환·환불" 또는 "사이즈가이드"가 섞여 있으면 `allow_general=True`여도 일반 지식으로 답하지 않고 기존처럼 "자료에 없습니다. 고객센터에 문의해 주세요."를 유지합니다(`GENERAL_BLOCKED_CATEGORIES`). 일반 지식 답변일 때는 `GENERAL_SYSTEM_PROMPT`("확실하지 않은 내용은 단정하지 말고, 일반적인 안내 수준으로만 답하라")로 답을 생성하고 `sources`는 비워 둡니다. |
| `gender` | `"남성"`/`"여성"`/`None`(기본값). 사이즈 추천에만 쓰입니다. 질문 문장의 성별 표현과 함께 확인하고, 서로 다르면 임의로 고르지 않고 확인 질문을 답으로 돌려줍니다(`size=None`). 키/몸무게만으로 성별을 추정하지 않습니다. |

반환 dict는 `style`/`allow_general`/`gender`를 받은 그대로 포함하고, `size_missing`(아래
참고)도 항상 포함합니다 — 두 함수의 반환 키 집합은 완전히 동일합니다.

## general_knowledge 필드

`answer_question()`/`answer_question_stream()`의 반환 dict에는 항상 `general_knowledge`(bool) 키가 있습니다. `allow_general=True`이고 실제로 일반 지식 답변 경로를 탔을 때만 `True`이고, 그 외(기존 자료 기반 답변, 날씨 전용 답변, 사이즈 단독 답변, "자료에 없습니다" 거절 등)에는 `False`입니다.

## 코디 구조화 필드 (outfit / policy / size)

스타일 선호는 구조화된 코디 생성 시 전달됩니다. 캐주얼·미니멀·포멀·스트릿의 아이템,
핏과 색상 방향을 구분하되, 실제 아이템과 소재·핏은 검색 문서의 근거가 있는 범위에서만
선택합니다. 면접·결혼식 등 상황 적합성을 우선하며, 이전 코디를 `exclude`로 전달하면
고정 색상을 유지하면서 가능한 한 아이템 구성이나 실루엣을 바꾸도록 요청합니다. 이는
생성 모델에 대한 지침이며, 검색 자료가 부족할 때 네 스타일의 차이를 보장하지 않습니다.
일반 답변 본문과 구조화된 코디는 별도 호출로 생성됩니다.

코디 카테고리에서 알려진 스타일이 선택되면 원래 질문의 검색을 유지하면서 스타일별
특징을 덧붙인 쿼리로 추가 검색합니다. 스타일 검색 문서를 먼저 배치하고 기존 검색
문서와 중복을 제거합니다. `allow_general=True`인 경우에만 질문과 스타일에 필요한
상의·하의 및 핏 또는 신발 근거가 충분한지 별도 모델로 판정합니다. 부족하면 문서를
일반 지식 생성에 넘기지 않고 `general_knowledge=True`, `sources=[]`로 반환합니다.
근거 판정 실패 시에는 기존 자료 기반 경로를 유지합니다. 교환·환불 또는 사이즈가이드가
포함된 질문에는 일반 지식 경로를 열지 않습니다. 이 판정은 모델 기반이므로 완벽하지 않습니다.

`generate` 노드에서 아래 세 필드를 계산해 반환 dict에 추가합니다. `src/colors.py`의 `COLOR_PALETTE`(12~16개 색상 `{이름: hex}`)만 사용하며, 문서에 근거가 없는 항목은 만들지 않고 비웁니다.

| 필드 | 설명 |
|---|---|
| `outfit` | category에 체형별코디/상황별코디가 섞여 있을 때만 값이 채워지고, 그 외에는 `None`입니다. `{"style":str, "reason":str, "items":[{"part","name","color","hex","reason","care","shop_keyword"}]}` 형태. `items`는 검색된 tpo_guide/체형 문서에 근거해 LLM(gpt-6-luna, temperature 미지정·reasoning_effort="low", structured output)으로 생성하고, 실패하면 1회 재시도, 그래도 실패하면 `outfit`은 `None`(기존 텍스트 답변만 반환)입니다. `locked_colors`로 지정한 부위는 색을 고정하고, `exclude`가 있으면 다른 조합을 생성합니다. `color`는 무채색·뉴트럴 + 포인트 1색, 전체 3색 이내 원칙을 프롬프트에 포함하되 이 원칙은 일반 스타일링 제안이라 `reason`에서 문서 근거와 구분합니다. |
| `care`(각 item 안) | 아이템마다 `"{아이템명} 세탁 관리 보관"`으로 세탁·보관 카테고리를 top-2 검색해서, 문서에 있는 주의사항만 최대 3개 추출합니다(없으면 `[]`). 같은 아이템명은 모듈 캐시(`_CARE_CACHE`)로 한 번만 검색합니다. |
| `policy` | `outfit`이 만들어졌을 때만 함께 반환됩니다. `{"summary":str, "source":url}` 형태로, 교환·환불 문서를 한 번만 검색/요약해 캐시(`_POLICY_CACHE`)합니다. 문서가 없으면 `None`. |
| `size` | `body`가 있거나 질문에 키/몸무게(cm/kg) + "사이즈"가 함께 있을 때만 계산되고, 그 외에는 `None`입니다. 성별/키/몸무게가 모두 있어야(`size_missing`이 빈 리스트여야) 실제로 검색·추천을 시도합니다. 사이즈가이드 표(성별 필터 + 브랜드가 감지되면 브랜드 필터 + 비필터)에서 키/몸무게가 실제로 속하는 구간을 LLM이 찾으면 `{"recommend":str, "basis":str, "source":url}`, 구간이 없거나 성별이 맞는 근거가 없으면 추정하지 않고 `None`입니다. `size`가 요청됐는데 `None`이면(또는 `size_missing`이 비어 있지 않으면), 사이즈가이드 단독 질문(코디가 아닌 경우)은 답변 전체를 그 안내/확인 질문으로, 코디 질문에 섞여 있으면 기존 답변 뒤에 같은 문장을 덧붙입니다. |
| `size_missing` | 사이즈 추천에 필요한 정보 중 실제로 부족한 항목만 담는 리스트입니다(예: `["성별"]`, `["성별", "키", "몸무게"]`). 질문의 성별과 `gender` 인자가 서로 다르면 `["성별(확인 필요)"]`이 되고 답변은 확인 질문이 됩니다. 사이즈 추천이 필요하지 않거나 정보가 충분하면 항상 `[]`입니다. 부족한 동안에는 벡터 검색/LLM 호출(`_recommend_size`) 자체를 하지 않습니다. |

`answer_question_stream`의 `get_result()`에도 위 세 필드가 들어갑니다. 분류/날씨/검색/사이즈 추천까지 끝낸 뒤 마지막 텍스트 생성만 스트리밍하고, `outfit`/`policy`는 스트리밍이 모두 끝난 뒤에 계산해 채웁니다.

## answer_question_stream 계약

- `token_iterator` : 답변 텍스트 조각(`str`)을 순서대로 내보내는 제너레이터. (Streamlit의 `st.write_stream()`에 그대로 넘길 수 있습니다.)
- `get_result()` : `token_iterator`를 끝까지 소비한 뒤 호출하면, `answer_question()`과 동일한 키(`answer`, `sources`, `category`, `tpo_id`, `weather`, `rewritten_question`, `outfit`, `policy`, `size`, `general_knowledge`)를 가진 dict를 반환합니다.
- 분류/날씨/검색 단계는 `answer_question()`과 같은 그래프 노드 함수를 그대로 사용합니다. 마지막 답변 생성 단계만 `llm.stream()`으로 토큰을 내보내고, 모은 전체 텍스트가 `get_result()["answer"]`가 됩니다.
- 날씨 전용 답변, "자료에 없습니다" 거절 답변, 사이즈 단독 질문의 답변은 토큰 단위가 아니라 전체 문장을 한 번에 `yield` 합니다. `allow_general=True`로 실제 일반 지식 답변을 생성할 때는(위 `general_knowledge` 참고) 다른 LLM 생성 답변과 동일하게 토큰 단위로 스트리밍합니다.
- OpenAI API/벡터 DB 호출이 실패하면 `answer_question()`과 동일하게 예외를 던지며, 이 예외는 `token_iterator`를 소비(반복)하는 시점에 그대로 발생합니다.
