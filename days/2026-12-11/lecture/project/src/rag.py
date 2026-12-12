# -*- coding: utf-8 -*-
"""
의류 쇼핑몰 CS 챗봇 RAG 프로젝트 - RAG 검색/응답 로직

build_db.py(Chroma)와 build_db_qdrant.py(Qdrant)로 미리 만들어둔 벡터 DB를
"읽기만" 해서, 질문 -> (분류) -> (검색) -> (답변 생성) 과정을
LangGraph의 StateGraph로 구성합니다.

※ 이 파일은 벡터 DB를 새로 만들거나 수정하지 않습니다. (읽기 전용)
※ Streamlit 화면(app.py)은 이 파일의 answer_question()을 가져다 쓰면 됩니다.
"""

import atexit
import os
import re
import threading
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Optional, TypedDict

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_qdrant import QdrantVectorStore
from pydantic import BaseModel, Field

import config
import weather as weather_mod
from colors import COLOR_PALETTE
from prompts import (
    CARE_SYSTEM_PROMPT,
    CARE_USER_TEMPLATE,
    CATEGORIES,
    CLASSIFY_SYSTEM_PROMPT,
    CLASSIFY_USER_TEMPLATE,
    CONDENSE_SYSTEM_PROMPT,
    CONDENSE_USER_TEMPLATE,
    GENERAL_SYSTEM_PROMPT,
    GENERAL_USER_TEMPLATE,
    GENERATE_SYSTEM_PROMPT_COORDI,
    GENERATE_SYSTEM_PROMPT_INFO,
    GENERATE_USER_TEMPLATE,
    OUTFIT_SYSTEM_PROMPT_TEMPLATE,
    OUTFIT_USER_TEMPLATE,
    POLICY_SYSTEM_PROMPT,
    POLICY_USER_TEMPLATE,
    SIZE_SYSTEM_PROMPT,
    SIZE_USER_TEMPLATE,
)

_ROOT_ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
if _ROOT_ENV_PATH.exists():
    load_dotenv(_ROOT_ENV_PATH)
else:
    load_dotenv()
_API_KEY = os.environ.get("OPENAI_API_KEY", "")

# ----------------------------------------------------------------------
# 개인정보 마스킹 / 불량 소스 제외
# ----------------------------------------------------------------------
# source_hygiene.py 모듈이 있으면 그걸 쓰고, 없으면 아래 기본 구현을 그대로 씁니다.
# (현재 프로젝트에는 이 모듈 파일이 없어서 항상 기본 구현이 쓰입니다.)
try:
    from source_hygiene import excluded_source, mask_contacts
except ImportError:  # pragma: no cover

    def excluded_source(source: str) -> bool:
        # 내용이 깨져 있거나 부정확한 것으로 확인된 특정 기사 하나만 결과에서 제외합니다.
        return "AKR20250820164433397" in (source or "")

    def mask_contacts(text: str) -> str:
        text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[이메일 숨김]", text)
        text = re.sub(r"01[016789]-?\d{3,4}-?\d{4}", "[전화번호 숨김]", text)
        return text

# ----------------------------------------------------------------------
# 브랜드 별칭 사전 (한글 브랜드명 -> CSV에 실제로 적힌 영문 brand 값)
# "사이즈가이드" 카테고리 질문에 이 사전의 한글 브랜드명이 들어있으면
# category 필터에 brand 필터를 추가로 걸어줍니다.
# ----------------------------------------------------------------------
BRAND_ALIASES = {
    "나이키": "Nike", "아디다스": "adidas", "자라": "Zara", "망고": "Mango",
    "리바이스": "Levi's", "뉴발란스": "New Balance", "폴로": "Polo Ralph Lauren",
    "라코스테": "Lacoste", "컬럼비아": "Columbia", "탑샵": "Topshop",
    "디젤": "Diesel", "캘빈클라인": "Calvin Klein", "게스": "GUESS",
    "휴고보스": "HUGO BOSS", "갭": "GAP", "에이치앤엠": "H&M",
    "언더아머": "Under Armour", "룰루레몬": "lululemon", "파타고니아": "Patagonia",
    "더노스페이스": "The North Face", "리복": "Reebok", "퓨마": "PUMA",
    "피엘라": "FILA", "아식스": "ASICS", "무인양품": "MUJI", "무지": "MUJI",
}


def detect_brand(question: str) -> Optional[str]:
    """질문 문장 안에 BRAND_ALIASES의 한글 브랜드명이 있으면 영문 brand 값을 반환합니다."""
    for alias, brand in BRAND_ALIASES.items():
        if alias in question:
            return brand
    return None


# "신발" 관련 질문 단서 (브랜드의 CSV 사이즈표는 의류 치수표라서 신발 사이즈 정보가 없음 ->
# 이런 질문은 doc_type="text"인 블로그/기사 청크를 우선 봐야 함)
SHOE_SIZE_KEYWORDS = ["신발", "운동화", "구두", "슈즈"]
SHOE_SIZE_NUMBER_RE = re.compile(r"\b2[0-9]0\b")  # 220~290 같은 신발 사이즈 숫자


def _has_shoe_size_clue(question: str) -> bool:
    if any(keyword in question for keyword in SHOE_SIZE_KEYWORDS):
        return True
    return bool(SHOE_SIZE_NUMBER_RE.search(question))


# ----------------------------------------------------------------------
# 날씨 반영 조건
# ----------------------------------------------------------------------
# 질문에 아래 키워드 중 하나가 있고, 분류된 category에 체형별코디/상황별코디가
# 포함될 때만 날씨를 조회합니다 (그 외에는 날씨 노드를 건너뜁니다).
WEATHER_KEYWORDS = ["오늘", "지금", "날씨", "요즘"]
WEATHER_RELEVANT_CATEGORIES = {"체형별코디", "상황별코디"}


def _should_fetch_weather(question: str, categories: list[str]) -> bool:
    has_keyword = any(keyword in question for keyword in WEATHER_KEYWORDS)
    has_category = any(cat in WEATHER_RELEVANT_CATEGORIES for cat in categories)
    return has_keyword and has_category


# ----------------------------------------------------------------------
# 날씨 "전용" 질문 판별 (classify보다 먼저 검사)
# ----------------------------------------------------------------------
# 날씨 단서만 있고 코디 단서가 없으면 "날씨가 궁금한 것"으로 보고,
# classify/검색/LLM 호출을 모두 건너뛴 채 날씨 API 결과로만 바로 답합니다.
# 코디 단서가 같이 있으면(예: "오늘 뭐 입지?") 기존 분류->검색 흐름으로 보냅니다.
WEATHER_ONLY_CLUE_KEYWORDS = ["날씨", "기온", "몇 도", "몇도", "추워", "더워", "비 와", "비와", "눈 와"]
OUTFIT_CLUE_KEYWORDS = ["입지", "입을", "옷", "코디", "뭐 입", "어울", "출근룩", "하객룩", "데이트룩"]


def _is_weather_only_question(question: str) -> bool:
    has_weather_clue = any(keyword in question for keyword in WEATHER_ONLY_CLUE_KEYWORDS)
    has_outfit_clue = any(keyword in question for keyword in OUTFIT_CLUE_KEYWORDS)
    return has_weather_clue and not has_outfit_clue


def _season_keywords_for(weather: dict) -> set:
    """날씨 label에 맞는 season 키워드 집합을 반환합니다 (tpo_guide 청크의 season 필터링용)."""
    if weather["label"] == "따뜻한 날씨":
        return {"봄", "여름"}
    return {"가을", "겨울"}


def _reorder_by_season(docs: list, weather: Optional[dict]) -> list:
    """날씨가 있으면 season이 맞는 문서를 앞으로 보내고, 나머지는 뒤로 보냅니다."""
    if not weather:
        return docs
    target_seasons = _season_keywords_for(weather)

    def matches(doc) -> bool:
        season_str = doc.metadata.get("season", "")
        return any(season in season_str for season in target_seasons)

    matched = [doc for doc in docs if matches(doc)]
    unmatched = [doc for doc in docs if not matches(doc)]
    return matched + unmatched


# ----------------------------------------------------------------------
# sources의 "text" 필드용 원본 문서 캐시
# ----------------------------------------------------------------------
# data/data_01~05_*.txt 는 "[문서N] 제목" 줄로 시작하는 블록이 구분선으로 이어진
# 수집 원본 파일입니다. 청크 메타데이터의 title로 이 블록을 찾아 본문 전체를
# sources[].text 에 담습니다 (처음 필요할 때 한 번만 읽어서 캐시).
RAW_DOC_FILES = [
    "data_01_교환_환불_정책_안내.txt",
    "data_02_소재별_세탁_보관법_안내.txt",
    "data_03_사이즈_가이드.txt",
    "data_04_체형별_코디_추천.txt",
    "data_05_상황별_코디_추천.txt",
]

# text를 채우는 카테고리 (그 외 카테고리/날씨 전용 답변은 빈 문자열)
TEXT_INCLUDED_CATEGORIES = {"교환·환불", "세탁·보관"}

MAX_SOURCE_TEXT_LEN = 3000
SOURCE_TEXT_TRUNCATION_SUFFIX = "…(이하 생략, 전체는 출처 링크에서 확인)"

_DOC_TITLE_RE = re.compile(r"^\[문서\d+\][ \t]*(.+?)[ \t]*\r?\n", re.MULTILINE)
_SEPARATOR_LINE_RE = re.compile(r"^[=\-]{3,}$")

_RAW_DOC_CACHE: Optional[dict[str, str]] = None


def _normalize_title(title: str) -> str:
    return re.sub(r"\s+", " ", title.strip())


def _parse_raw_doc_blocks(text: str) -> dict[str, str]:
    """원본 파일 하나를 {정규화된 제목: 본문} 으로 쪼갭니다 (제목·출처 줄 제외, 구분선 제거)."""
    blocks: dict[str, str] = {}
    matches = list(_DOC_TITLE_RE.finditer(text))
    for i, match in enumerate(matches):
        title = _normalize_title(match.group(1))
        body_start = match.end()
        body_end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body_lines = text[body_start:body_end].splitlines()
        if body_lines and body_lines[0].strip().startswith("출처:"):
            body_lines = body_lines[1:]
        body_lines = [line for line in body_lines if not _SEPARATOR_LINE_RE.match(line.strip())]
        body = "\n".join(body_lines).strip()
        blocks.setdefault(title, body)
    return blocks


def _get_raw_documents() -> dict[str, str]:
    global _RAW_DOC_CACHE
    if _RAW_DOC_CACHE is None:
        cache: dict[str, str] = {}
        for filename in RAW_DOC_FILES:
            path = os.path.join(config.BASE_DIR, "data", filename)
            try:
                with open(path, "r", encoding="utf-8-sig") as f:
                    content = f.read()
            except OSError:
                continue
            for key, value in _parse_raw_doc_blocks(content).items():
                cache.setdefault(key, value)
        _RAW_DOC_CACHE = cache
    return _RAW_DOC_CACHE


def _truncate_source_text(text: str) -> str:
    if len(text) <= MAX_SOURCE_TEXT_LEN:
        return text
    return text[:MAX_SOURCE_TEXT_LEN] + SOURCE_TEXT_TRUNCATION_SUFFIX


def _get_source_text(title: str, fallback_content: str) -> str:
    """title로 원본 문서 본문을 찾아 반환합니다. 못 찾으면 청크 page_content를 대신 사용합니다."""
    raw_docs = _get_raw_documents()
    body = raw_docs.get(_normalize_title(title))
    if body is None:
        body = fallback_content
    return _truncate_source_text(mask_contacts(body))


# ----------------------------------------------------------------------
# 코디(체형별코디/상황별코디) 카테고리 판별 (답변 형식 선택용)
# ----------------------------------------------------------------------
COORDI_CATEGORIES = {"체형별코디", "상황별코디"}


def _is_coordi_category(categories: list[str]) -> bool:
    return any(cat in COORDI_CATEGORIES for cat in categories)


# ----------------------------------------------------------------------
# allow_general=True 여도 일반 지식 답변을 허용하지 않는 카테고리
# (교환·환불은 쇼핑몰 정책, 사이즈가이드는 사이즈 수치라서 틀리면 안 됨)
# ----------------------------------------------------------------------
GENERAL_BLOCKED_CATEGORIES = {"교환·환불", "사이즈가이드"}


def _is_general_blocked(categories: list[str]) -> bool:
    return any(cat in GENERAL_BLOCKED_CATEGORIES for cat in categories)


def _has_legal_question(question: str) -> bool:
    return bool(re.search(r"법률|법령|전자상거래법|소비자기본법|제\s*\d+\s*조", question))


def _missing_requested_article(question: str, docs: list[Document]) -> bool:
    articles = re.findall(r"제\s*(\d+)\s*조", question)
    if not articles:
        return False
    context = " ".join(str(d.metadata.get("locator", "")) + " " + str(d.metadata.get("title", "")) for d in docs)
    return any(not re.search(rf"제\s*{re.escape(n)}\s*조(?!\d)", context) for n in articles)


def _is_refusal_answer(answer: str) -> bool:
    return bool(re.search(r"자료에\s*없(?:습니다|어요|어)|근거가\s*없(?:습니다|어요)", answer))


def _returns_scope_prefix(question: str, categories: list[str]) -> str:
    """구매 경로가 불명확한 환불 답변에는 적용 범위와 확인 질문을 먼저 표시한다."""
    if "교환·환불" not in categories:
        return ""
    compact = re.sub(r"\s+", "", question).lower()
    offline = any(x in compact for x in ("오프라인", "매장", "직접구매", "현장구매"))
    online = any(x in compact for x in ("온라인", "인터넷", "통신판매"))
    if offline and not online:
        return ""
    if online and not offline:
        return "**온라인 구매 기준 안내입니다.**\n\n"
    return "**온라인 구매 기준 안내입니다.** 온라인에서 구매하셨나요, 아니면 오프라인 매장에서 구매하셨나요?\n\n"


# ----------------------------------------------------------------------
# 대화 기록 -> 질문 재작성(condense)
# ----------------------------------------------------------------------
MAX_HISTORY_TURNS = 6
MAX_HISTORY_MESSAGES = MAX_HISTORY_TURNS * 2
MAX_HISTORY_ASSISTANT_CHARS = 300


def _format_history(history: list[dict]) -> str:
    trimmed = history[-MAX_HISTORY_MESSAGES:]
    lines = []
    for turn in trimmed:
        role = turn.get("role", "user")
        content = turn.get("content", "")
        if role == "assistant" and len(content) > MAX_HISTORY_ASSISTANT_CHARS:
            content = content[:MAX_HISTORY_ASSISTANT_CHARS] + "…"
        speaker = "사용자" if role == "user" else "챗봇"
        lines.append(f"{speaker}: {content}")
    return "\n".join(lines)


def _condense_question(question: str, history: list[dict]) -> str:
    """history를 참고해 question을 독립적인 질문으로 재작성합니다. 실패하면 원래 질문을 반환합니다."""
    try:
        _require_api_key()
        llm = _get_condense_llm()
        prompt = [
            SystemMessage(content=CONDENSE_SYSTEM_PROMPT),
            HumanMessage(
                content=CONDENSE_USER_TEMPLATE.format(
                    history=_format_history(history), question=question
                )
            ),
        ]
        response = _invoke_with_retry(llm.invoke, prompt, error_label="OpenAI API(질문 재작성)")
        rewritten = (response.content or "").strip()
        return rewritten or question
    except Exception:
        return question


# ----------------------------------------------------------------------
# 분류 결과를 구조화된 형태로 받기 위한 pydantic 스키마
# ----------------------------------------------------------------------
class ClassificationResult(BaseModel):
    categories: list[str] = Field(
        description="질문에 해당하는 카테고리 목록. 5개 카테고리 이름 또는 '기타'만 사용."
    )


class OutfitEvidence(BaseModel):
    sufficient: bool = Field(description="질문 상황과 선택 스타일에 적합한 상의 및 하의와 핏 또는 신발의 근거가 문서에 충분하면 true")


class StyleFitResult(BaseModel):
    style_ok: bool = Field(description="아이템 구성의 핵심 의류 종류나 핏이 선택 스타일 방향에 뚜렷하게 맞으면 true")
    reason: str = Field(default="", description="맞지 않다면 어떤 점이 스타일과 어긋나는지 1문장")


# ----------------------------------------------------------------------
# 코디 구조화(outfit)/세탁 관리/교환·환불 요약/사이즈 추천용 pydantic 스키마
# ----------------------------------------------------------------------
class OutfitItemModel(BaseModel):
    part: str = Field(description="상의/하의/아우터/신발/가방 중 하나")
    name: str = Field(description="아이템 이름 (예: 셔츠)")
    color: str = Field(description="색상 팔레트 이름 중 하나")
    reason: str = Field(description="이 아이템을 고른 이유 1문장")
    shop_keyword: str = Field(description="쇼핑 검색에 쓸 키워드 (예: 네이비 셔츠)")


class OutfitModel(BaseModel):
    style: str = Field(description="코디 스타일 이름")
    reason: str = Field(description="전체 추천 이유 2~3문장")
    items: list[OutfitItemModel]


class CareResult(BaseModel):
    care: list[str] = Field(description="세탁/관리/보관 주의사항 목록. 없으면 빈 리스트.")


class PolicySummaryResult(BaseModel):
    summary: str = Field(description="교환·환불 정책 핵심 2~3줄 요약")


class SizeRecommendationResult(BaseModel):
    top: str = Field(default="", description="근거가 확인된 상의 추천 사이즈. 근거 없으면 빈 문자열")
    bottom: str = Field(default="", description="근거가 확인된 하의 추천 사이즈. 근거 없으면 빈 문자열")
    basis: str = Field(default="", description="근거가 있는 항목에 대해서만 표 기준 설명. 근거 없으면 빈 문자열")


# ----------------------------------------------------------------------
# OpenAI API 재시도 유틸
# ----------------------------------------------------------------------
def _invoke_with_retry(
    func, *args, max_retries: int = 3, base_delay: float = 1.0, error_label: str = "OpenAI API", **kwargs
):
    """
    OpenAI API 호출(임베딩/LLM)이나 벡터 DB 검색이 실패하면 최대 max_retries번까지
    지수 백오프(1초, 2초, 4초...)로 재시도합니다.
    끝까지 실패하면 어떤 단계(error_label)에서 실패했는지 + 원본 오류 메시지를 함께 담아서 던집니다.
    (예: "OpenAI API" 호출 실패와 "벡터 DB 검색" 실패를 구분해서 보여줍니다.)
    """
    last_error: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            return func(*args, **kwargs)
        except Exception as exc:  # 다양한 예외를 공통으로 처리
            last_error = exc
            if attempt < max_retries:
                time.sleep(base_delay * (2 ** (attempt - 1)))
    raise RuntimeError(
        f"[{error_label}] 호출이 {max_retries}번 모두 실패했습니다. "
        f"원본 오류({type(last_error).__name__}): {last_error}"
    ) from last_error


def _require_api_key() -> None:
    if not _API_KEY:
        raise RuntimeError(
            "OPENAI_API_KEY가 설정되지 않았습니다. .env 파일에 OPENAI_API_KEY=... 를 추가해주세요."
        )


# ----------------------------------------------------------------------
# Qdrant payload 보정용 서브클래스
# ----------------------------------------------------------------------
# build_db_qdrant.py는 payload를 {"text": 본문, **metadata} 형태로 "평평하게" 저장했습니다.
# (langchain_qdrant의 기본 가정은 payload가 {"page_content":..., "metadata": {...}} 형태로
#  중첩되어 있는 것이라서, 그대로 쓰면 metadata가 전부 빈 값으로 읽힙니다.)
# 벡터 DB 저장 형식(build_db_qdrant.py, qdrant_db/)은 건드리지 않기로 했으므로,
# 조회할 때 payload를 해석하는 부분만 아래처럼 보정합니다.
class FlatPayloadQdrantVectorStore(QdrantVectorStore):
    @classmethod
    def _document_from_point(cls, scored_point, collection_name, content_payload_key, metadata_payload_key):
        payload = dict(scored_point.payload or {})
        text = payload.pop(content_payload_key, "")
        metadata = payload  # 나머지 키(category, title, source, tpo_id 등)가 전부 metadata
        metadata["_id"] = scored_point.id
        metadata["_collection_name"] = collection_name
        return Document(page_content=text, metadata=metadata)


# ----------------------------------------------------------------------
# 벡터스토어 / LLM 준비 (처음 쓸 때 한 번만 만들고 캐시)
# ----------------------------------------------------------------------
_VECTORSTORE_CACHE: dict[str, Any] = {}
_CLASSIFY_LLM = None
_GENERATE_LLM = None
_CONDENSE_LLM = None
_OUTFIT_LLM = None
_CARE_LLM = None
_POLICY_LLM = None
_SIZE_LLM = None
_GRAPH_CACHE: dict[str, Any] = {}

# 아이템명 -> 세탁·관리 주의사항 캐시 (같은 아이템 재검색 방지)
_CARE_CACHE: dict[str, list[str]] = {}
# 교환·환불 정책 요약 캐시 (한 번만 검색/요약)
_POLICY_CACHE: dict[str, Any] = {}


def _close_cached_vectorstores() -> None:
    """프로세스 종료 시 캐시된 Qdrant/Chroma 클라이언트를 명시적으로 닫습니다.
    (Qdrant 로컬 모드는 파일 잠금을 걸기 때문에, 닫지 않고 종료되면 다음 실행에서
    "already accessed by another instance" 오류가 날 수 있습니다.)"""
    for store in list(_VECTORSTORE_CACHE.values()):
        client = getattr(store, "client", None)
        if client is not None and hasattr(client, "close"):
            try:
                client.close()
            except Exception:
                pass
    _VECTORSTORE_CACHE.clear()


atexit.register(_close_cached_vectorstores)


class _CachedQueryEmbeddings(Embeddings):
    """검색 문장 임베딩을 최근 것부터 기억해 두고 같은 문장이면 다시 요청하지 않습니다.
    (한 질문 안에서도 TPO 검색·카테고리 검색이 같은 질문 문장을 여러 번 임베딩합니다.)
    문서 임베딩(embed_documents)은 그대로 넘깁니다."""

    def __init__(self, inner: Embeddings, max_items: int = 512):
        self._inner = inner
        self._max_items = max_items
        self._cache: "OrderedDict[str, list[float]]" = OrderedDict()
        self._lock = threading.Lock()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._inner.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        with self._lock:
            if text in self._cache:
                self._cache.move_to_end(text)
                return self._cache[text]
        vector = self._inner.embed_query(text)
        with self._lock:
            self._cache[text] = vector
            while len(self._cache) > self._max_items:
                self._cache.popitem(last=False)
        return vector


_EMBEDDINGS: Optional[_CachedQueryEmbeddings] = None


def _get_embeddings() -> _CachedQueryEmbeddings:
    global _EMBEDDINGS
    if _EMBEDDINGS is None:
        _EMBEDDINGS = _CachedQueryEmbeddings(
            OpenAIEmbeddings(model=config.EMBEDDING_MODEL, api_key=_API_KEY)
        )
    return _EMBEDDINGS


# 코디 카드(아이템별 세탁 정보·교환·환불 요약)를 만들 때 여러 작업을 동시에 돌립니다.
# 바깥 작업(_OUTFIT_EXECUTOR)이 안쪽 작업(_IO_EXECUTOR)을 기다리므로, 서로 막히지 않도록
# 실행기를 둘로 나눕니다. 안쪽 작업은 다른 작업을 다시 맡기지 않습니다.
_OUTFIT_EXECUTOR = ThreadPoolExecutor(max_workers=4, thread_name_prefix="rag-outfit")
_IO_EXECUTOR = ThreadPoolExecutor(max_workers=8, thread_name_prefix="rag-io")
# 로컬 Qdrant 는 여러 스레드가 동시에 검색해도 안전하다는 보장이 없어서 검색 자체는 한 번에
# 하나씩 합니다. 오래 걸리는 임베딩(OpenAI 호출)은 잠금 밖에서 먼저 끝내 두므로 동시에 진행됩니다.
_DB_LOCK = threading.Lock()


def _similarity_search(vectorstore, query: str, k: int, filt) -> list[Document]:
    _get_embeddings().embed_query(query)  # 잠금 밖에서 미리 임베딩 (결과는 캐시에 남음)
    with _DB_LOCK:
        return vectorstore.similarity_search(query, k=k, filter=filt)


def _get_vectorstore(vector_db: str):
    """config.VECTOR_DB(또는 전달받은 vector_db) 값에 따라 Chroma/Qdrant 벡터스토어를 로드합니다."""
    if vector_db in _VECTORSTORE_CACHE:
        return _VECTORSTORE_CACHE[vector_db]

    embeddings = _get_embeddings()

    if vector_db == "chroma":
        store = Chroma(
            collection_name=config.COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=config.CHROMA_DB_PATH,
        )
    elif vector_db == "qdrant":
        store = FlatPayloadQdrantVectorStore.from_existing_collection(
            collection_name=config.QDRANT_COLLECTION,
            embedding=embeddings,
            path=config.QDRANT_PATH,
            content_payload_key="text",
        )
    else:
        raise ValueError(f"알 수 없는 VECTOR_DB 값입니다: {vector_db} (chroma 또는 qdrant만 가능)")

    _VECTORSTORE_CACHE[vector_db] = store
    return store


def _get_classify_llm():
    global _CLASSIFY_LLM
    if _CLASSIFY_LLM is None:
        base_llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
        _CLASSIFY_LLM = base_llm.with_structured_output(ClassificationResult)
    return _CLASSIFY_LLM


def _get_generate_llm():
    global _GENERATE_LLM
    if _GENERATE_LLM is None:
        _GENERATE_LLM = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
    return _GENERATE_LLM


def _get_condense_llm():
    global _CONDENSE_LLM
    if _CONDENSE_LLM is None:
        _CONDENSE_LLM = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
    return _CONDENSE_LLM


def _get_outfit_llm():
    """코디 구조화(outfit) 생성용 LLM. exclude로 다른 조합을 뽑아야 할 때가 있어 약간의 온도를 둡니다."""
    global _OUTFIT_LLM
    if _OUTFIT_LLM is None:
        base_llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
        _OUTFIT_LLM = base_llm.with_structured_output(OutfitModel)
    return _OUTFIT_LLM


def _get_care_llm():
    global _CARE_LLM
    if _CARE_LLM is None:
        base_llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
        _CARE_LLM = base_llm.with_structured_output(CareResult)
    return _CARE_LLM


def _get_policy_llm():
    global _POLICY_LLM
    if _POLICY_LLM is None:
        base_llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
        _POLICY_LLM = base_llm.with_structured_output(PolicySummaryResult)
    return _POLICY_LLM


def _get_size_llm():
    global _SIZE_LLM
    if _SIZE_LLM is None:
        base_llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low")
        _SIZE_LLM = base_llm.with_structured_output(SizeRecommendationResult)
    return _SIZE_LLM


def _search(
    vector_db: str,
    vectorstore,
    query: str,
    category: str,
    brand: Optional[str] = None,
    k: int = 5,
    doc_type: Optional[str] = None,
    gender: Optional[str] = None,
) -> list[Document]:
    """category(+필요하면 brand, doc_type, gender)로 필터링해서 상위 k개 문서를 검색합니다.
    gender는 size_table 청크의 metadata.gender("남성"/"여성")와 정확히 일치하는 문서만 남깁니다."""
    if vector_db == "chroma":
        conditions = [{"category": category}]
        if brand:
            conditions.append({"brand": brand})
        if doc_type:
            conditions.append({"doc_type": doc_type})
        if gender:
            conditions.append({"gender": gender})
        filt = conditions[0] if len(conditions) == 1 else {"$and": conditions}
        return _similarity_search(vectorstore, query, k, filt)

    # qdrant
    from qdrant_client import models

    conditions = [models.FieldCondition(key="category", match=models.MatchValue(value=category))]
    if brand:
        conditions.append(models.FieldCondition(key="brand", match=models.MatchValue(value=brand)))
    if doc_type:
        conditions.append(models.FieldCondition(key="doc_type", match=models.MatchValue(value=doc_type)))
    if gender:
        conditions.append(models.FieldCondition(key="gender", match=models.MatchValue(value=gender)))
    filt = models.Filter(must=conditions)
    return _similarity_search(vectorstore, query, k, filt)


def _search_official_returns(vector_db: str, vectorstore, query: str, k: int = 7) -> list[Document]:
    """공식 법령·고시·분쟁 사례·판매처 정책만 검색한다."""
    types = ["law", "administrative_rule", "dispute_case", "retailer_policy"]
    if vector_db == "chroma":
        filt = {"$and": [{"category": "교환·환불"}, {"source_type": {"$in": types}}]}
    else:
        from qdrant_client import models
        filt = models.Filter(must=[
            models.FieldCondition(key="category", match=models.MatchValue(value="교환·환불")),
            models.FieldCondition(key="source_type", match=models.MatchAny(any=types)),
        ])
    return _similarity_search(vectorstore, query, k, filt)


# ----------------------------------------------------------------------
# LangGraph 상태(state) 정의
# ----------------------------------------------------------------------
class RAGState(TypedDict):
    question: str
    lat: float
    lon: float
    category: list[str]
    weather: Optional[dict]
    docs: list[Document]
    answer: str
    sources: list[dict]
    tpo_id: Optional[str]
    history: list[dict]
    rewritten_question: str
    style: Optional[str]
    exclude: Optional[list[dict]]
    locked_colors: Optional[dict[str, str]]
    body: Optional[dict]
    outfit: Optional[dict]
    policy: Optional[dict]
    size: Optional[dict]
    allow_general: bool
    general_knowledge: bool
    gender: Optional[str]
    size_missing: list[str]


def _make_condense_node():
    def condense_node(state: RAGState) -> dict:
        history = state.get("history") or []
        question = state["question"]
        if not history:
            return {"question": question, "rewritten_question": question}
        rewritten = _condense_question(question, history)
        return {"question": rewritten, "rewritten_question": rewritten}

    return condense_node


def _make_classify_node(vector_db: str):
    def classify_node(state: RAGState) -> dict:
        _require_api_key()
        llm = _get_classify_llm()
        prompt = [
            SystemMessage(content=CLASSIFY_SYSTEM_PROMPT),
            HumanMessage(content=CLASSIFY_USER_TEMPLATE.format(question=state["question"])),
        ]
        result: ClassificationResult = _invoke_with_retry(
            llm.invoke, prompt, error_label="OpenAI API(질문 분류)"
        )
        categories = [c for c in result.categories if c in CATEGORIES] or ["기타"]
        if _has_legal_question(state["question"]) and "교환·환불" not in categories:
            categories = [c for c in categories if c != "기타"] + ["교환·환불"]
        # 분류 결과가 "기타"와 실제 카테고리가 섞여 나오면 실제 카테고리를 우선합니다.
        if len(categories) > 1 and "기타" in categories:
            categories = [c for c in categories if c != "기타"]

        # 날씨 단서와 코디 단서가 둘 다 있는데 "기타"로 분류됐다면(예: "오늘 날씨 어때? 뭐 입지?")
        # classify LLM이 복합 질문을 놓친 것으로 보고 "상황별코디"로 보정합니다.
        # (코디 단서만 있고 날씨 단서가 없는 질문은 이 보정을 타지 않고 분류 결과를 그대로 씁니다.)
        if categories == ["기타"]:
            question = state["question"]
            has_weather_clue = any(k in question for k in WEATHER_ONLY_CLUE_KEYWORDS)
            has_outfit_clue = any(k in question for k in OUTFIT_CLUE_KEYWORDS)
            if has_weather_clue and has_outfit_clue:
                categories = ["상황별코디"]

        return {"category": categories}

    return classify_node


def _route_after_classify(state: RAGState) -> str:
    if state["category"] == ["기타"]:
        return "generate"
    if _should_fetch_weather(state["question"], state["category"]):
        return "weather"
    return "retrieve"


def _make_weather_node():
    def weather_node(state: RAGState) -> dict:
        weather = weather_mod.get_weather(state.get("lat", 37.57), state.get("lon", 126.98))
        return {"weather": weather}

    return weather_node


def _route_entry(state: RAGState) -> str:
    """classify보다 먼저 거치는 입구 분기: 날씨 전용 질문이면 classify를 건너뜁니다."""
    if _is_weather_only_question(state["question"]):
        return "weather_only"
    return "classify"


def _make_weather_only_node():
    def weather_only_node(state: RAGState) -> dict:
        weather = weather_mod.get_weather(state.get("lat", 37.57), state.get("lon", 126.98))

        if not weather:
            return {
                "answer": "날씨 정보를 가져오지 못했습니다. 잠시 후 다시 시도해 주세요.",
                "sources": [],
                "category": "날씨",
                "tpo_id": None,
                "weather": None,
            }

        answer = (
            f"현재 위치의 기온은 {weather['temp']}도({weather['label']}), "
            f"날씨는 {weather['desc']}입니다. 오늘 입을 옷이 궁금하시면 "
            "'오늘 뭐 입지?'라고 물어보세요."
        )
        return {
            "answer": answer,
            "sources": [
                {"title": "Open-Meteo", "source": "https://open-meteo.com", "text": "", "category": ""}
            ],
            "category": "날씨",
            "tpo_id": None,
            "weather": weather,
        }

    return weather_only_node


def _make_retrieve_node(vector_db: str):
    def retrieve_node(state: RAGState) -> dict:
        _require_api_key()
        vectorstore = _get_vectorstore(vector_db)
        categories = state["category"]
        weather = state.get("weather")
        question = state["question"]
        brand = detect_brand(question) if "사이즈가이드" in categories else None

        docs: list[Document] = []
        seen = set()

        def add_doc(doc: Document) -> None:
            key = (doc.metadata.get("title"), doc.metadata.get("source"), doc.page_content[:80])
            if key in seen:
                return
            seen.add(key)
            docs.append(doc)

        # 1) "상황별코디"가 섞여 있으면, TPO 가이드(doc_type="tpo_guide")를 별도로 찾아서
        #    문서 목록 맨 앞에 배치합니다. (TPO 청크는 짧아서 긴 블로그 청크에 밀리기 쉬움)
        if "상황별코디" in categories:
            tpo_candidates = _invoke_with_retry(
                _search,
                vector_db,
                vectorstore,
                question,
                "상황별코디",
                None,
                5,
                "tpo_guide",
                error_label="벡터 DB 검색(TPO 가이드)",
            )
            if weather:
                tpo_candidates = _reorder_by_season(tpo_candidates, weather)
            for doc in tpo_candidates[:2]:
                add_doc(doc)

        # 2) 카테고리별 일반 검색
        for cat in categories:
            if cat == "교환·환불":
                # 배송비/반품비 질문은 전자상거래법 제18조(반환 비용·환급) 근거가 빠지기 쉬워서
                # 해당 조항을 직접 겨냥한 검색을 공식 자료 검색보다 먼저 추가합니다.
                if any(k in question for k in ("배송비", "반품비", "제18조")):
                    statute_docs = _invoke_with_retry(
                        _search_official_returns,
                        vector_db,
                        vectorstore,
                        "전자상거래법 제18조 청약철회 반환 비용 배송비",
                        3,
                        error_label="벡터 DB 검색(전자상거래법 제18조)",
                    )
                    for doc in statute_docs:
                        add_doc(doc)

                official = _invoke_with_retry(
                    _search_official_returns, vector_db, vectorstore, question,
                    error_label="벡터 DB 검색(공식 교환·환불)",
                )
                for doc in official:
                    # 특정 판매처 정책은 사용자가 그 판매처를 물었을 때만 사용한다.
                    retailer = doc.metadata.get("retailer")
                    if retailer and retailer.casefold() not in question.casefold():
                        continue
                    add_doc(doc)
                if official:
                    # 공식 근거가 있으면 상충하거나 오래된 비공식 문서를 섞지 않는다.
                    continue
            if cat == "사이즈가이드":
                # 브랜드가 감지돼도 brand 필터만 쓰면 brand 메타데이터가 없는 문서(블로그 글 등)가
                # 전부 걸러지므로, (a) brand 필터 상위 3개 + (b) 필터 없는 사이즈가이드 상위 5개를 합칩니다.
                collected: list[Document] = []
                if brand:
                    collected.extend(
                        _invoke_with_retry(
                            _search, vector_db, vectorstore, question, cat, brand, 3,
                            error_label="벡터 DB 검색(사이즈가이드+브랜드)",
                        )
                    )
                collected.extend(
                    _invoke_with_retry(
                        _search, vector_db, vectorstore, question, cat, None, 5,
                        error_label="벡터 DB 검색(사이즈가이드)",
                    )
                )
                if _has_shoe_size_clue(question):
                    # 신발 사이즈 질문이면 사이즈표(size_table)보다 블로그/기사 글(text)을 우선 봅니다.
                    collected.sort(key=lambda d: 0 if d.metadata.get("doc_type") == "text" else 1)
                for doc in collected:
                    add_doc(doc)
                continue

            # 상황별코디 + 날씨 정보가 있으면 후보를 더 많이 뽑아서 계절이 맞는 문서를 우선 배치합니다.
            use_season_priority = cat == "상황별코디" and weather
            k = 10 if use_season_priority else 5

            results = _invoke_with_retry(
                _search, vector_db, vectorstore, question, cat, None, k,
                error_label="벡터 DB 검색",
            )
            if use_season_priority:
                results = _reorder_by_season(results, weather)[:5]

            for doc in results:
                if cat == "교환·환불" and doc.metadata.get("retailer"):
                    if doc.metadata["retailer"].casefold() not in question.casefold():
                        continue
                add_doc(doc)

        # 코디에만 스타일 검색을 추가한다. 기존 질문 검색과 TPO/계절 처리는 유지한다.
        if "체형별코디" in categories and "어깨" in question and "좁" in question:
            specific = _invoke_with_retry(
                _search, vector_db, vectorstore, "어깨가 좁은 체형 상의 가로 스트라이프 코디",
                "체형별코디", None, 5, error_label="벡터 DB 검색(좁은 어깨)",
            )
            specific.sort(key=lambda d: 0 if re.search(r"어깨.{0,20}좁|좁.{0,20}어깨", d.page_content, re.S) else 1)
            original = docs
            docs = []
            seen.clear()
            for doc in specific + original:
                add_doc(doc)
        style = state.get("style")
        if style in STYLE_SEARCH_HINTS and _is_coordi_category(categories):
            style_docs = []
            query = f"{question} {style} 스타일 {STYLE_SEARCH_HINTS[style]}"
            for cat in categories:
                if cat not in COORDI_CATEGORIES:
                    continue
                found = _invoke_with_retry(
                    _search, vector_db, vectorstore, query, cat, None, 5,
                    error_label="벡터 DB 검색(스타일)",
                )
                if cat == "상황별코디" and weather:
                    found = _reorder_by_season(found, weather)
                style_docs.extend(found)
            # 스타일 검색 결과를 앞에 두되 기존 검색 결과도 빠짐없이 유지한다.
            original = docs
            docs = []
            seen.clear()
            for doc in style_docs + original:
                add_doc(doc)

        return {"docs": docs}

    return retrieve_node


def _build_context(docs: list[Document], weather: Optional[dict] = None) -> str:
    parts = []
    if weather:
        parts.append(
            f"[참고: 현재 날씨] 오늘 기온은 {weather['temp']}도({weather['label']})입니다. "
            f"날씨 상태: {weather['desc']}."
        )
    for i, doc in enumerate(docs, start=1):
        if excluded_source(doc.metadata.get("source", "")):
            continue
        title = doc.metadata.get("title", "(제목 없음)")
        source = doc.metadata.get("source", "(출처 없음)")
        fields = ("source_type", "locator", "effective_date", "purchase_channel", "retailer", "review_status")
        meta = " / ".join(f"{key}: {doc.metadata[key]}" for key in fields if doc.metadata.get(key))
        content = mask_contacts(doc.page_content)
        parts.append(f"[문서{i}] 제목: {title} / 출처: {source}" + (f" / {meta}" if meta else "") + f"\n{content}")
    return "\n\n".join(parts)


def _build_sources(docs: list[Document]) -> list[dict]:
    """검색된 문서들로 sources 목록을 만듭니다 (title, source는 기존과 동일, text/category 추가)."""
    sources = []
    seen = set()
    for doc in docs:
        source = doc.metadata.get("source", "(출처 없음)")
        if excluded_source(source):
            continue
        title = doc.metadata.get("title", "(제목 없음)")
        category = doc.metadata.get("category", "")
        key = (title, source)
        if key in seen:
            continue
        seen.add(key)
        text = _get_source_text(title, doc.page_content) if category in TEXT_INCLUDED_CATEGORIES else ""
        sources.append({"title": title, "source": source, "text": text, "category": category})
    return sources


_PALETTE_NAMES_TEXT = ", ".join(COLOR_PALETTE.keys())

# 검색 방향이지 고정 추천 목록이 아니다.
STYLE_SEARCH_HINTS = {
    "캐주얼": "편안한 일상 데님 맨투맨 카디건 운동화",
    "미니멀": "무지 절제된 실루엣 뉴트럴 간결한 디자인",
    "포멀": "격식 테일러드 재킷 드레스 셔츠 정장 구두",
    "스트릿": "오버핏 후드 그래픽 카고 배기 데님 볼드 스니커즈",
}


def _needs_general_outfit(question: str, style: Optional[str], docs: list[Document], weather: Optional[dict]) -> bool:
    """선택 스타일에 맞는 근거의 충분성을 판단한다. 실패 시 자료 기반 경로를 유지한다."""
    if not docs or style not in STYLE_SEARCH_HINTS:
        return False
    prompt = [
        SystemMessage(content="참고 문서만으로 질문의 상황과 선택 스타일에 적합한 코디를 구성할 수 있는지 엄격히 판정하세요. 상의와 하의 및 스타일을 구별하는 핏 또는 신발에 관한 구체적 근거가 있어야 합니다. 관련 없는 계절, 성별, 상황 또는 다른 스타일 문서는 근거가 아닙니다. 근거를 추정하지 마세요."),
        HumanMessage(content=f"질문: {question}\n스타일: {style}\n참고 문서:\n{_build_context(docs, weather)}"),
    ]
    try:
        llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low").with_structured_output(OutfitEvidence)
        return not _invoke_with_retry(llm.invoke, prompt, error_label="코디 근거 판정").sufficient
    except Exception:
        return False


def _check_style_fit(outfit: OutfitModel, style: Optional[str]) -> bool:
    """생성된 outfit.items의 핵심 의류 종류/핏이 선택 스타일 방향에 뚜렷하게 맞는지 판정합니다.
    style이 알려진 스타일이 아니면 검증을 건너뜁니다(기존 동작 유지). 판정 자체가 실패하면
    무한 재생성을 피하기 위해 통과로 간주합니다."""
    if style not in STYLE_SEARCH_HINTS:
        return True
    items_desc = "; ".join(f"{it.part} {it.color} {it.name}" for it in outfit.items)
    prompt = [
        SystemMessage(
            content=(
                "아래 코디 아이템 구성이 선택한 스타일 방향에 뚜렷하게 맞는지 판정하세요. "
                "핵심 의류 종류나 핏이 그 스타일과 명백히 어긋나면(예: 포멀에 그래픽 티셔츠나 "
                "카고 팬츠, 미니멀에 과한 로고·장식, 스트릿에 지나치게 격식 있는 정장만 있는 "
                "경우 등) false로 답하세요. 단순 색상 차이만으로는 false로 판정하지 마세요."
            )
        ),
        HumanMessage(content=f"스타일: {style}\n아이템 구성: {items_desc}"),
    ]
    try:
        llm = ChatOpenAI(model=config.LLM_MODEL, api_key=_API_KEY, reasoning_effort="low").with_structured_output(
            StyleFitResult
        )
        return _invoke_with_retry(llm.invoke, prompt, error_label="스타일 적합성 판정").style_ok
    except Exception:
        return True


def _general_outfit_question(question: str, style: Optional[str], weather: Optional[dict]) -> str:
    return f"{question}\n선택 스타일: {style or '미지정'}\n날씨: {weather or '정보 없음'}\n키와 몸무게만으로 체형 특성을 추정하지 마세요. 존재하지 않는 상품, 브랜드, 가격, 재고나 URL을 만들지 마세요."


def _format_locked_colors(locked_colors: Optional[dict[str, str]]) -> str:
    if not locked_colors:
        return "(없음)"
    return ", ".join(f"{part}={color}" for part, color in locked_colors.items())


def _format_exclude(exclude: Optional[list[dict]]) -> str:
    if not exclude:
        return "(없음)"
    lines = []
    for i, prev in enumerate(exclude, start=1):
        items = prev.get("items") if isinstance(prev, dict) else None
        if not items:
            continue
        desc = ", ".join(f"{it.get('part')} {it.get('color')} {it.get('name')}" for it in items)
        lines.append(f"조합{i}: {desc}")
    return "\n".join(lines) if lines else "(없음)"


def _generate_outfit(
    question: str,
    context: str,
    style: Optional[str],
    locked_colors: Optional[dict[str, str]],
    exclude: Optional[list[dict]],
) -> Optional[OutfitModel]:
    """코디를 아이템 단위로 구조화합니다. 실패하면 1회 재시도, 그래도 실패하면 None."""
    system_prompt = OUTFIT_SYSTEM_PROMPT_TEMPLATE.format(palette_names=_PALETTE_NAMES_TEXT)
    user_prompt = OUTFIT_USER_TEMPLATE.format(
        context=context,
        question=question,
        style=style or "(선호 없음)",
        locked_colors=_format_locked_colors(locked_colors),
        exclude=_format_exclude(exclude),
    )
    prompt = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
    llm = _get_outfit_llm()
    result: Optional[OutfitModel] = None
    style_retried = False
    for _ in range(2):  # 전체 최대 2회(= 1회 재생성)로 제한
        try:
            candidate = llm.invoke(prompt)
        except Exception:
            continue
        if _has_unstated_body_claim(candidate, question):
            prompt.append(
                HumanMessage(content="사용자가 말하지 않은 체형 특성을 단정했습니다. 체형 관련 추정 없이 다시 작성하세요.")
            )
            continue
        if not style_retried and not _check_style_fit(candidate, style):
            style_retried = True
            result = candidate
            prompt.append(
                HumanMessage(
                    content=(
                        f"생성한 코디가 '{style}' 스타일과 뚜렷하게 다릅니다. 핵심 의류 종류나 "
                        f"핏을 '{style}' 방향에 맞게 참고 문서 범위 안에서 다시 구성하세요."
                    )
                )
            )
            continue
        result = candidate
        break

    if result is None:
        return None
    # 재생성 후에도 스타일이 맞지 않으면, 근거 없는 상황을 지어내지 않고 한계만 짧게 명시합니다.
    if style_retried and style in STYLE_SEARCH_HINTS and not _check_style_fit(result, style):
        result.reason = result.reason.rstrip() + f" 다만 참고 문서의 한계로 일부 항목은 '{style}' 스타일과 다를 수 있습니다."
    return result


_BODY_CLAIM_RE = re.compile(r"(?:마른|마르신|뚱뚱한|통통한|상체(?:가|는|\s)*\s*(?:큰|넓은|발달)|하체(?:가|는|\s)*\s*(?:큰|넓은|발달)|어깨(?:가|는|\s)*\s*(?:넓은|좁은))\s*(?:체형|분|사람)?")


def _has_unstated_body_claim(outfit: OutfitModel, question: str) -> bool:
    generated = " ".join([outfit.reason] + [item.reason for item in outfit.items])
    return any(match.group().strip() not in question for match in _BODY_CLAIM_RE.finditer(generated))


def _generate_general_outfit(question, style, weather, locked_colors, exclude):
    """문서 없이 일반 지식만으로 구조화 코디를 생성한다."""
    system = OUTFIT_SYSTEM_PROMPT_TEMPLATE.format(palette_names=_PALETTE_NAMES_TEXT)
    system = system.replace('아래 "참고 문서" 내용만을 근거로 코디를 아이템 단위로 구성하세요.',
                            '일반적인 패션 지식으로 코디를 아이템 단위로 구성하세요.')
    system = system.replace('참고 문서에 있는 내용만 바탕으로 아이템을 구성하세요. 문서에 없는 내용을 지어내지 마세요.',
                            '일반적인 패션 지식만 사용하고 특정 상품, 브랜드, 가격, 재고, URL을 만들지 마세요.')
    system = system.replace('참고 문서에 근거한 범위에서', '일반적인 패션 지식에 따라')
    system = system.replace('문서에 있으면', '상황에 맞으면').replace('문서에 근거가 있으면', '상황에 맞으면')
    system = system.replace('핏과 소재가 문서에 없으면\n   추측하지 말고 생략하세요.', '핏과 소재는 상황에 맞게 제안하세요.')
    system += "\n이 답변은 일반 지식입니다. 키와 몸무게만으로 체형 특성을 추정하지 마세요."
    user = OUTFIT_USER_TEMPLATE.format(context="일반 지식 (참고 문서 없음)",
        question=_general_outfit_question(question, style, weather), style=style or "(선호 없음)",
        locked_colors=_format_locked_colors(locked_colors), exclude=_format_exclude(exclude))
    messages = [SystemMessage(content=system), HumanMessage(content=user)]
    try:
        model = _invoke_with_retry(_get_outfit_llm().invoke, messages, error_label="일반 지식 코디")
        if _has_unstated_body_claim(model, question):
            return None
        style_note = ""
        if not _check_style_fit(model, style):
            # 일반 지식 경로도 스타일 재생성은 요청당 최대 1회만 허용합니다.
            messages.append(HumanMessage(content=(
                f"생성한 코디가 '{style}' 스타일과 뚜렷하게 다릅니다. 핵심 의류 종류나 핏을 "
                f"'{style}' 방향에 맞게 다시 구성하세요."
            )))
            retried = _invoke_with_retry(_get_outfit_llm().invoke, messages, error_label="일반 지식 코디(스타일 재생성)")
            if _has_unstated_body_claim(retried, question):
                pass  # 재생성 결과에 체형 단정이 생기면 원래 결과를 그대로 사용합니다.
            else:
                model = retried
                if not _check_style_fit(model, style):
                    style_note = f" 다만 일반 지식 기준으로도 일부 항목은 '{style}' 스타일과 다를 수 있습니다."
        reason = model.reason.rstrip() + style_note
        return {"style": model.style, "reason": reason, "items": _finalize_outfit_items(model.items, locked_colors)}
    except Exception:
        return None


def _finalize_outfit_items(
    items: list[OutfitItemModel], locked_colors: Optional[dict[str, str]]
) -> list[dict]:
    """locked_colors 로 색을 고정하고, 팔레트에서 hex 를 가져와 최종 item dict 를 만듭니다."""
    locked_colors = locked_colors or {}
    finalized = []
    for item in items:
        color = locked_colors.get(item.part, item.color)
        hex_value = COLOR_PALETTE.get(color, "")
        finalized.append(
            {
                "part": item.part,
                "name": item.name,
                "color": color,
                "hex": hex_value,
                "reason": item.reason,
                "care": [],  # _get_item_care() 로 이후에 채움
                "shop_keyword": item.shop_keyword,
            }
        )
    return finalized


def _get_item_care(item_name: str, vector_db: str) -> list[str]:
    """아이템명으로 세탁·보관 카테고리를 검색(top-2)해서 문서에 있는 주의사항만 뽑습니다 (캐시됨)."""
    if item_name in _CARE_CACHE:
        return _CARE_CACHE[item_name]

    try:
        vectorstore = _get_vectorstore(vector_db)
        docs = _invoke_with_retry(
            _search, vector_db, vectorstore, f"{item_name} 세탁 관리 보관", "세탁·보관", None, 2,
            error_label="벡터 DB 검색(아이템 세탁·관리)",
        )
    except Exception:
        docs = []

    care: list[str] = []
    if docs:
        try:
            llm = _get_care_llm()
            prompt = [
                SystemMessage(content=CARE_SYSTEM_PROMPT),
                HumanMessage(
                    content=CARE_USER_TEMPLATE.format(context=_build_context(docs), item_name=item_name)
                ),
            ]
            result: CareResult = _invoke_with_retry(
                llm.invoke, prompt, error_label="OpenAI API(세탁·관리 추출)"
            )
            care = result.care[:3]
        except Exception:
            care = []

    _CARE_CACHE[item_name] = care
    return care


def _get_policy_info(vector_db: str) -> Optional[dict]:
    """교환·환불 문서를 한 번만 검색/요약해서 캐시합니다. 문서가 없으면 None."""
    if "value" in _POLICY_CACHE:
        return _POLICY_CACHE["value"]

    try:
        vectorstore = _get_vectorstore(vector_db)
        docs = _invoke_with_retry(
            _search_official_returns, vector_db, vectorstore, "온라인 의류 청약철회 기간 반환 비용 환급", 7,
            error_label="벡터 DB 검색(공식 교환·환불 정책)",
        )
        docs = [doc for doc in docs if doc.metadata.get("source_type") in {"law", "administrative_rule"}]
    except Exception:
        docs = []

    info = None
    if docs:
        try:
            llm = _get_policy_llm()
            prompt = [
                SystemMessage(content=POLICY_SYSTEM_PROMPT),
                HumanMessage(content=POLICY_USER_TEMPLATE.format(context=_build_context(docs))),
            ]
            result: PolicySummaryResult = _invoke_with_retry(
                llm.invoke, prompt, error_label="OpenAI API(교환·환불 요약)"
            )
            info = {"summary": result.summary, "source": docs[0].metadata.get("source", "")}
        except Exception:
            info = None

    _POLICY_CACHE["value"] = info
    return info


def _build_outfit_and_policy(
    question: str,
    docs: list[Document],
    weather: Optional[dict],
    vector_db: str,
    style: Optional[str],
    exclude: Optional[list[dict]],
    locked_colors: Optional[dict[str, str]],
) -> tuple[Optional[dict], Optional[dict]]:
    """outfit(아이템별 구조화)과 policy(교환·환불 요약)를 함께 만듭니다."""
    context = _build_context(docs, weather)
    outfit_model = _generate_outfit(question, context, style, locked_colors, exclude)
    if outfit_model is None:
        return None, None

    items = _finalize_outfit_items(outfit_model.items, locked_colors)
    # 아이템별 세탁 정보와 교환·환불 요약은 서로 기다릴 필요가 없으므로 동시에 찾습니다.
    # (예전에는 아이템 하나씩 차례로 찾느라 코디 카드가 늦게 나왔습니다.)
    policy_future = _IO_EXECUTOR.submit(_get_policy_info, vector_db)
    names = list(dict.fromkeys(item["name"] for item in items))
    care_by_name = dict(zip(names, _IO_EXECUTOR.map(lambda name: _get_item_care(name, vector_db), names)))
    for item in items:
        item["care"] = care_by_name[item["name"]]

    outfit = {"style": outfit_model.style, "reason": outfit_model.reason, "items": items}
    policy = policy_future.result()
    return outfit, policy


# ----------------------------------------------------------------------
# 키/몸무게(+가슴/허리/엉덩이둘레) -> 사이즈 추천
# ----------------------------------------------------------------------
_HEIGHT_RE = re.compile(r"(?<![-\d])(\d{2,3})\s*cm")
_WEIGHT_RE = re.compile(r"(\d{2,3})\s*kg")
_CHEST_RE = re.compile(r"가슴\s*(?:둘레)?(?:\s*[가은는:=]\s*|\s*)(?<![-\d])(\d{2,3}(?:\.\d+)?)(?!\d)\s*(?:cm)?(?!\s*인치)", re.I)
_WAIST_RE = re.compile(r"허리\s*(?:둘레)?(?:\s*[가은는:=]\s*|\s*)(?<![-\d])(\d{2,3}(?:\.\d+)?)(?!\d)\s*(?:cm)?(?!\s*인치)", re.I)
_HIP_RE = re.compile(r"엉덩이\s*(?:둘레)?(?:\s*[가은는:=]\s*|\s*)(?<![-\d])(\d{2,3}(?:\.\d+)?)(?!\d)\s*(?:cm)?(?!\s*인치)", re.I)
# 평소 입는 사이즈 (app.py 의 사이즈 추천 대화가 "평소 상의는 55(90) 사이즈를 입어요.",
# "하의는 허리 26인치를 입어요." 처럼 보냅니다). 값은 그대로 사이즈 추천 지시문에 넘깁니다.
_USUAL_TOP_RE = re.compile(r"평소\s*상의(?:는)?\s*(\S{1,12}?)\s*사이즈")
_USUAL_BOTTOM_RE = re.compile(r"하의(?:는)?\s*(허리\s*\d{2}\s*인치|\S{1,12}?\s*사이즈)")
_GENDER_MALE_WORDS = ("남성", "남자")
_GENDER_FEMALE_WORDS = ("여성", "여자")


def _extract_body(question: str, body: Optional[dict]) -> dict:
    """body 인자에 값이 있으면 그걸 쓰고, 없으면 질문 문장에서 '175cm 70kg', '가슴둘레 95cm' 같은
    표현을 추출합니다. 가슴/허리/엉덩이둘레를 먼저 추출해서, 남은 문장에서만 키(height)를 찾아
    "허리 80cm"의 80을 키로 잘못 읽는 일을 막습니다."""
    result: dict[str, Any] = {}
    if body:
        for key in ("height", "weight", "chest", "waist", "hip"):
            if body.get(key):
                result[key] = body[key]

    remaining = question
    for field, pattern in (("chest", _CHEST_RE), ("waist", _WAIST_RE), ("hip", _HIP_RE)):
        if field in result:
            continue
        m = pattern.search(remaining)
        if m:
            result[field] = float(m.group(1))
            remaining = remaining[: m.start()] + " " * (m.end() - m.start()) + remaining[m.end() :]

    if "height" not in result:
        m = _HEIGHT_RE.search(remaining)
        if m:
            result["height"] = int(m.group(1))
    if "weight" not in result:
        m = _WEIGHT_RE.search(question)
        if m:
            result["weight"] = int(m.group(1))
    for field, pattern in (("usual_top", _USUAL_TOP_RE), ("usual_bottom", _USUAL_BOTTOM_RE)):
        m = pattern.search(question)
        if m:
            result[field] = m.group(1).strip()
    return result


def _wants_size_recommendation(question: str, body_info: dict) -> bool:
    if any(body_info.get(k) for k in ("height", "weight", "chest", "waist", "hip")):
        return True
    if (body_info.get("usual_top") or body_info.get("usual_bottom")) and "사이즈" in question:
        return True
    has_measure = bool(
        _HEIGHT_RE.search(question)
        or _WEIGHT_RE.search(question)
        or _CHEST_RE.search(question)
        or _WAIST_RE.search(question)
        or _HIP_RE.search(question)
    )
    return has_measure and "사이즈" in question


def _detect_gender_from_text(question: str) -> Optional[str]:
    has_male = any(w in question for w in _GENDER_MALE_WORDS)
    has_female = any(w in question for w in _GENDER_FEMALE_WORDS)
    if has_male and not has_female:
        return "남성"
    if has_female and not has_male:
        return "여성"
    return None


def _resolve_gender(question: str, gender: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """(최종 성별, 충돌 시 되물을 문장) 을 반환합니다. gender 인자와 질문 문장의 성별이
    서로 다르면 임의로 하나를 고르지 않고 확인 질문 문장을 함께 돌려줍니다."""
    text_gender = _detect_gender_from_text(question)
    if gender and text_gender and gender != text_gender:
        return None, (
            f"질문에서는 {text_gender}, 선택하신 성별은 {gender}으로 서로 다릅니다. "
            "어느 성별 기준으로 사이즈를 안내해 드릴까요?"
        )
    return (gender or text_gender), None


def _compute_size_missing(body_info: dict, gender: Optional[str]) -> list[str]:
    """사이즈 추천에 필요한 정보 중 실제로 부족한 항목만 반환합니다 (충분하면 빈 리스트).
    가슴/허리/엉덩이둘레 중 하나라도 있거나 평소 입는 사이즈를 알려줬으면 그걸로 충분하므로
    키/몸무게는 요구하지 않고, 둘 다 없을 때만 기존처럼 키/몸무게를 요구합니다."""
    missing = []
    if not gender:
        missing.append("성별")
    has_girth = bool(body_info.get("chest") or body_info.get("waist") or body_info.get("hip"))
    has_usual = bool(body_info.get("usual_top") or body_info.get("usual_bottom"))
    if not has_girth and not has_usual:
        if not body_info.get("height"):
            missing.append("키")
        if not body_info.get("weight"):
            missing.append("몸무게")
    return missing


def _sanitize_size_basis(basis: str, top: str, bottom: str) -> str:
    """top만 있는데 basis에 하의 관련 문장이 섞여 있거나, bottom만 있는데 상의 관련
    문장이 섞여 있으면 그 문장을 지워서 안내와 실제 근거가 안 맞는 걸 막습니다."""
    if not basis:
        return ""
    if top and not bottom:
        kept = [
            sent.strip() for sent in re.split(r"(?<=[.!?])\s+", basis)
            if sent.strip() and not any(tok in sent for tok in ("하의", "허리", "엉덩이", "W3", "W2"))
        ]
        return " ".join(kept).strip()
    if bottom and not top:
        kept = [
            sent.strip() for sent in re.split(r"(?<=[.!?])\s+", basis)
            if sent.strip() and not any(tok in sent for tok in ("상의", "가슴"))
        ]
        return " ".join(kept).strip()
    return basis.strip()


def _compose_recommend(top: str, bottom: str) -> str:
    """기존 'recommend' 필드(하위 호환용)를 top/bottom으로부터 만듭니다."""
    if top and bottom:
        return f"상의 {top} / 하의 {bottom}"
    if top:
        return f"상의 {top}"
    if bottom:
        return f"하의 {bottom}"
    return ""


def _recommend_size(
    question: str, body_info: dict, vector_db: str, gender: Optional[str] = None
) -> Optional[dict]:
    """사이즈가이드 표(성별+브랜드 필터 + 비필터)에서 키/몸무게(+가슴/허리/엉덩이둘레)가
    속하는 구간을 찾습니다. 구간이 없거나 성별이 맞는 근거가 없으면 추정하지 않고 None을
    반환합니다. 상의는 가슴둘레·키, 하의는 허리·엉덩이둘레 근거가 있을 때만 각각 채웁니다."""
    height = body_info.get("height")
    weight = body_info.get("weight")
    chest = body_info.get("chest")
    waist = body_info.get("waist")
    hip = body_info.get("hip")
    brand = detect_brand(question)

    docs: list[Document] = []
    seen = set()

    def add(doc: Document) -> None:
        key = (doc.metadata.get("title"), doc.page_content[:80])
        if key in seen:
            return
        seen.add(key)
        docs.append(doc)

    try:
        vectorstore = _get_vectorstore(vector_db)
        query = f"{question} 사이즈표"
        if brand and gender:
            for doc in _invoke_with_retry(
                _search, vector_db, vectorstore, query, "사이즈가이드", brand, 3, None, gender,
                error_label="벡터 DB 검색(사이즈 추천+브랜드+성별)",
            ):
                add(doc)
        elif brand:
            for doc in _invoke_with_retry(
                _search, vector_db, vectorstore, query, "사이즈가이드", brand, 5,
                error_label="벡터 DB 검색(사이즈 추천+브랜드)",
            ):
                add(doc)
        if gender:
            for doc in _invoke_with_retry(
                _search, vector_db, vectorstore, query, "사이즈가이드", None, 5, None, gender,
                error_label="벡터 DB 검색(사이즈 추천+성별)",
            ):
                add(doc)
        for doc in _invoke_with_retry(
            _search, vector_db, vectorstore, query, "사이즈가이드", None, 5,
            error_label="벡터 DB 검색(사이즈 추천)",
        ):
            add(doc)
    except Exception:
        return None

    if not docs:
        return None

    brand_note = f" / 브랜드: {brand}" if brand else " (브랜드 미지정, 어느 브랜드/표 기준인지 밝혀주세요)"
    height_text = f"{height}cm" if height else "모름"
    weight_text = f"{weight}kg" if weight else "모름"
    gender_text = gender or "모름"
    measure_notes = []
    if chest:
        measure_notes.append(f"가슴둘레 {chest}cm")
    if waist:
        measure_notes.append(f"허리둘레 {waist}cm")
    if hip:
        measure_notes.append(f"엉덩이둘레 {hip}cm")
    extra_measurements = f"\n추가 신체 치수: {', '.join(measure_notes)}" if measure_notes else ""
    usual_top = body_info.get("usual_top")
    usual_bottom = body_info.get("usual_bottom")
    usual_notes = []
    if usual_top:
        usual_notes.append(f"상의 {usual_top}")
    if usual_bottom:
        usual_notes.append(f"하의 {usual_bottom}")
    if usual_notes:
        extra_measurements += f"\n평소 입는 사이즈: {', '.join(usual_notes)}"

    try:
        llm = _get_size_llm()
        prompt = [
            SystemMessage(content=SIZE_SYSTEM_PROMPT),
            HumanMessage(
                content=SIZE_USER_TEMPLATE.format(
                    context=_build_context(docs),
                    height=height_text,
                    weight=weight_text,
                    gender=gender_text,
                    brand_note=brand_note,
                )
                + extra_measurements
            ),
        ]
        result: SizeRecommendationResult = _invoke_with_retry(
            llm.invoke, prompt, error_label="OpenAI API(사이즈 추천)"
        )
    except Exception:
        return None

    # 상의는 가슴둘레·키·평소 상의 사이즈 근거가 있을 때만, 하의는 허리·엉덩이둘레·평소 하의
    # 사이즈 근거가 있을 때만 인정합니다.
    top = (result.top or "").strip() if (chest or height or usual_top) else ""
    bottom = (result.bottom or "").strip() if (waist or hip or usual_bottom) else ""
    if not top and not bottom:
        return None

    basis = _sanitize_size_basis((result.basis or "").strip(), top, bottom)
    return {
        "recommend": _compose_recommend(top, bottom),
        "top": top,
        "bottom": bottom,
        "basis": basis,
        "source": docs[0].metadata.get("source", ""),
    }


def _format_size_answer(
    size_info: Optional[dict],
    size_missing: Optional[list[str]] = None,
    conflict_message: Optional[str] = None,
) -> str:
    if conflict_message:
        return conflict_message
    if size_missing:
        return f"정확한 사이즈를 추천해 드리려면 {'·'.join(size_missing)} 정보가 필요합니다. 알려주시겠어요?"
    if size_info is None or (not size_info.get("top") and not size_info.get("bottom")):
        return "자료에 없습니다. 브랜드 사이즈표를 확인해 주세요."

    lines = ["1. **결론:** 근거가 확인된 부위의 추천 사이즈입니다."]
    if size_info.get("top"):
        lines.append(f"   - **상의:** {size_info['top']}")
    else:
        lines.append("   - **상의:** 가슴둘레 기준 표 정보가 없어 추천을 보류했어요(가슴둘레를 알려주시면 더 정확히 안내해 드릴 수 있어요).")

    if size_info.get("bottom"):
        lines.append(f"   - **하의:** {size_info['bottom']}")
    else:
        lines.append("   - **하의:** 허리·엉덩이둘레 기준 표 정보가 없어 추천을 보류했어요(허리·엉덩이둘레를 알려주시면 더 정확히 안내해 드릴 수 있어요).")

    if size_info.get("basis"):
        lines.append(f"\n2. **자세한 안내:**\n   1) {size_info['basis']}")
    return "\n".join(lines)


def _make_generate_node(vector_db: str):
    def generate_node(state: RAGState) -> dict:
        docs = state.get("docs", [])
        question = state["question"]
        category = state["category"]
        is_coordi = _is_coordi_category(category)
        body_info = _extract_body(question, state.get("body"))
        size_requested = _wants_size_recommendation(question, body_info) or ("사이즈가이드" in category and "사이즈" in question and not any(x in question for x in ("교환", "환불", "반품")))

        effective_gender, gender_conflict = _resolve_gender(question, state.get("gender"))
        size_missing: list[str] = []
        size_info = None
        if size_requested:
            if gender_conflict:
                size_missing = ["성별(확인 필요)"]
            else:
                size_missing = _compute_size_missing(body_info, effective_gender)
            if not size_missing:
                size_info = _recommend_size(question, body_info, vector_db, effective_gender)

        # 사이즈가이드 카테고리에서 키/몸무게 기반 사이즈 추천이 질문의 핵심이면, 일반 생성
        # 답변이 표에 없는 구간을 추측성으로 말할 수 있으므로 size 결과만으로 답을 구성합니다.
        pure_size_question = size_requested and "사이즈가이드" in category and not is_coordi
        if pure_size_question:
            return {
                "answer": _format_size_answer(size_info, size_missing, gender_conflict),
                "sources": _build_sources(docs) if docs else [],
                "tpo_id": None,
                "outfit": None,
                "policy": None,
                "size": size_info,
                "general_knowledge": False,
                "gender": effective_gender,
                "size_missing": size_missing,
            }

        if _has_legal_question(question) and _missing_requested_article(question, docs):
            return {"answer": "요청하신 법률 조항은 자료에 없습니다. 고객센터 또는 공식 법령을 확인해 주세요.", "sources": [], "tpo_id": None, "outfit": None, "policy": None, "size": None, "general_knowledge": False, "gender": effective_gender, "size_missing": size_missing}

        # category가 "기타"거나 검색 결과가 없으면 LLM 호출 없이 바로 거절 답변 (비용 절약)
        insufficient = (bool(docs) and is_coordi and state.get("allow_general", False)
                        and not _is_general_blocked(category)
                        and _needs_general_outfit(question, state.get("style"), docs, state.get("weather")))
        if category == ["기타"] or not docs or insufficient:
            allow_general = state.get("allow_general", False)
            if allow_general and not _is_general_blocked(category):
                _require_api_key()
                llm = _get_generate_llm()
                prompt = [
                    SystemMessage(content=GENERAL_SYSTEM_PROMPT),
                    HumanMessage(content=GENERAL_USER_TEMPLATE.format(question=_general_outfit_question(question, state.get("style"), state.get("weather")) if is_coordi else question)),
                ]
                response = _invoke_with_retry(
                    llm.invoke, prompt, error_label="OpenAI API(일반 지식 답변)"
                )
                return {
                    "answer": response.content,
                    "sources": [],
                    "tpo_id": None,
                    "outfit": _generate_general_outfit(question, state.get("style"), state.get("weather"), state.get("locked_colors"), state.get("exclude")) if is_coordi else None,
                    "policy": None,
                    "size": size_info,
                    "general_knowledge": True,
                    "gender": effective_gender,
                    "size_missing": size_missing,
                }
            return {
                "answer": "자료에 없습니다. 고객센터에 문의해 주세요.",
                "sources": [],
                "tpo_id": None,
                "outfit": None,
                "policy": None,
                "size": size_info,
                "general_knowledge": False,
                "gender": effective_gender,
                "size_missing": size_missing,
            }

        _require_api_key()
        llm = _get_generate_llm()
        context = _build_context(docs, state.get("weather"))
        system_prompt = GENERATE_SYSTEM_PROMPT_COORDI if is_coordi else GENERATE_SYSTEM_PROMPT_INFO
        style_hint = f"\n선택한 스타일: {state.get('style')}. 참고 문서에 근거하는 범위에서 이 스타일을 반영하세요." if is_coordi and state.get("style") else ""
        prompt = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=GENERATE_USER_TEMPLATE.format(context=context, question=question) + style_hint),
        ]
        response = _invoke_with_retry(llm.invoke, prompt, error_label="OpenAI API(답변 생성)")
        answer = _returns_scope_prefix(question, category) + response.content

        tpo_id = None
        for doc in docs:
            if doc.metadata.get("tpo_id"):
                tpo_id = doc.metadata["tpo_id"]
                break

        outfit, policy = (None, None)
        if is_coordi and not _is_refusal_answer(answer):
            outfit, policy = _build_outfit_and_policy(
                question,
                docs,
                state.get("weather"),
                vector_db,
                state.get("style"),
                state.get("exclude"),
                state.get("locked_colors"),
            )

        if size_requested and (size_info is None or size_missing):
            answer = answer.rstrip() + "\n\n" + _format_size_answer(size_info, size_missing, gender_conflict)

        return {
            "answer": answer,
            "sources": _build_sources(docs),
            "tpo_id": tpo_id,
            "outfit": outfit,
            "policy": policy,
            "size": size_info,
            "general_knowledge": False,
            "gender": effective_gender,
            "size_missing": size_missing,
        }

    return generate_node


def _build_graph(vector_db: str):
    from langgraph.graph import StateGraph, START, END

    graph = StateGraph(RAGState)
    graph.add_node("condense", _make_condense_node())
    graph.add_node("weather_only", _make_weather_only_node())
    graph.add_node("classify", _make_classify_node(vector_db))
    graph.add_node("weather", _make_weather_node())
    graph.add_node("retrieve", _make_retrieve_node(vector_db))
    graph.add_node("generate", _make_generate_node(vector_db))

    # history가 있으면 질문을 독립적인 질문으로 재작성합니다 (history 없으면 LLM 호출 없이 통과).
    graph.add_edge(START, "condense")

    # 날씨만 묻는 질문이면 classify를 거치지 않고 바로 weather_only로 끝냅니다.
    graph.add_conditional_edges(
        "condense",
        _route_entry,
        {"weather_only": "weather_only", "classify": "classify"},
    )
    graph.add_edge("weather_only", END)

    graph.add_conditional_edges(
        "classify",
        _route_after_classify,
        {"weather": "weather", "retrieve": "retrieve", "generate": "generate"},
    )
    graph.add_edge("weather", "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


def _get_graph(vector_db: str):
    if vector_db not in _GRAPH_CACHE:
        _GRAPH_CACHE[vector_db] = _build_graph(vector_db)
    return _GRAPH_CACHE[vector_db]


# ----------------------------------------------------------------------
# 최상위 함수: 화면(app.py) 쪽에서는 이 함수 시그니처/반환 키를 그대로 사용합니다.
#   answer_question(question, lat=37.57, lon=126.98) -> dict
#   {"answer":..., "sources":[{"title":..., "source":..., "text":..., "category":...}],
#    "category":[...], "tpo_id":..., "weather": {...} 또는 None, "rewritten_question":...}
# ----------------------------------------------------------------------
def answer_question(
    question: str,
    lat: float = 37.57,
    lon: float = 126.98,
    *,
    vector_db: Optional[str] = None,
    history: Optional[list[dict]] = None,
    style: Optional[str] = None,
    exclude: Optional[list[dict]] = None,
    locked_colors: Optional[dict[str, str]] = None,
    body: Optional[dict] = None,
    allow_general: bool = False,
    gender: Optional[str] = None,
    allow_general_knowledge: Optional[bool] = None,
) -> dict:
    """
    질문 하나를 받아서 (질문 재작성) -> 분류 -> (날씨 조회) -> (검색) -> 답변 생성 과정을 거쳐
    {"answer":..., "sources":[...], "category":[...], "tpo_id":..., "weather":...,
     "rewritten_question":..., "outfit":..., "policy":..., "size":..., "general_knowledge":...,
     "style":..., "allow_general":..., "gender":..., "size_missing":...}
    를 반환합니다.

    lat/lon : 날씨 조회에 쓸 위도/경도 (기본값은 서울).
    vector_db : 내부 테스트용 옵션. 지정하지 않으면 config.VECTOR_DB 값을 사용합니다.
    history : [{"role": "user"/"assistant", "content": "..."}] 형태의 과거 대화 기록
        (오래된 것부터). 비어 있거나 생략하면 질문 재작성 없이 기존과 동일하게 동작합니다.
    style : 코디 스타일 선호 (예: "캐주얼", "미니멀", "포멀", "스트릿"). 상황별코디/체형별코디일 때만 사용됩니다.
    exclude : 이전에 추천했던 outfit(이 함수의 반환값 중 "outfit") 목록. 있으면 같은 조합을 다시 추천하지 않습니다.
    locked_colors : {"상의": "네이비"} 형태. 해당 부위의 color는 그대로 유지하고 나머지만 다시 고릅니다.
    body : {"height": 175, "weight": 70} 형태. 없으면 질문 문장에서 "175cm 70kg" 같은 표현을 추출합니다.
    allow_general : False(기본값)면 기존과 완전히 동일하게 동작합니다. True이면, 검색된 자료로
        답할 근거가 없을 때만(category가 "기타"거나 검색 결과가 없을 때) 일반 지식으로 답합니다.
        단, category가 교환·환불이거나 사이즈가이드이면 allow_general=True여도 일반 지식으로
        답하지 않고 기존처럼 "자료에 없습니다. 고객센터에 문의해 주세요."를 유지합니다.
        일반 지식으로 답한 경우 sources는 비워 두고 반환값의 "general_knowledge"가 True가 됩니다.
        화면 토글이 켜졌을 때만 True를 명시적으로 전달하는 걸 기준으로 합니다.
    gender : "남성"/"여성"/None. 사이즈 추천에 쓰이며, 질문 문장에 성별이 명시돼 있으면 그것도
        함께 확인합니다. 둘이 다르면 임의로 고르지 않고 확인 질문을 답으로 돌려줍니다(size=None).
        키/몸무게로 성별을 추정하지는 않습니다.
    allow_general_knowledge : 과거 호출과의 호환을 위한 별칭입니다. allow_general이 기본값
        False인 상태에서 이 값이 주어지면 이 값을 씁니다. allow_general을 True로 명시적으로
        넘겼다면 그게 우선합니다(즉 allow_general=False가 기본값이라 둘 다 준 것처럼 보이는
        경우를 포함해, allow_general이 False이면 이 별칭 값이 그대로 적용됩니다).
    """
    _require_api_key()
    effective_allow_general = allow_general or bool(allow_general_knowledge)
    chosen_db = vector_db or config.VECTOR_DB
    graph = _get_graph(chosen_db)

    initial_state: RAGState = {
        "question": question,
        "lat": lat,
        "lon": lon,
        "category": [],
        "weather": None,
        "docs": [],
        "answer": "",
        "sources": [],
        "tpo_id": None,
        "history": history or [],
        "rewritten_question": question,
        "style": style,
        "exclude": exclude,
        "locked_colors": locked_colors,
        "body": body,
        "outfit": None,
        "policy": None,
        "size": None,
        "allow_general": effective_allow_general,
        "general_knowledge": False,
        "gender": gender,
        "size_missing": [],
    }
    result = graph.invoke(initial_state)

    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "category": result["category"],
        "tpo_id": result["tpo_id"],
        "weather": result["weather"],
        "rewritten_question": result["rewritten_question"],
        "outfit": result.get("outfit"),
        "policy": result.get("policy"),
        "size": result.get("size"),
        "general_knowledge": result.get("general_knowledge", False),
        "style": style,
        "allow_general": effective_allow_general,
        "gender": result.get("gender", gender),
        "size_missing": result.get("size_missing", []),
    }


# ----------------------------------------------------------------------
# 스트리밍 버전: answer_question과 같은 인자를 받아
#   (token_iterator, get_result) 튜플을 반환합니다.
#   - token_iterator : 답변 텍스트 조각(str)을 순서대로 내보내는 제너레이터
#   - get_result()   : token_iterator를 끝까지 소비한 뒤 호출하면
#                       answer_question과 같은 dict를 반환
# 분류/날씨/검색 단계는 answer_question과 동일한 그래프 노드 함수를 그대로 쓰고,
# 마지막 답변 생성 단계만 llm.stream()으로 조각을 내보냅니다.
# (날씨 전용 답변, "자료에 없습니다" 거절은 문장을 한 번에 내보냅니다.)
# ----------------------------------------------------------------------
def answer_question_stream(
    question: str,
    lat: float = 37.57,
    lon: float = 126.98,
    *,
    vector_db: Optional[str] = None,
    history: Optional[list[dict]] = None,
    style: Optional[str] = None,
    exclude: Optional[list[dict]] = None,
    locked_colors: Optional[dict[str, str]] = None,
    body: Optional[dict] = None,
    allow_general: bool = False,
    gender: Optional[str] = None,
    allow_general_knowledge: Optional[bool] = None,
):
    chosen_db = vector_db or config.VECTOR_DB
    effective_allow_general = allow_general or bool(allow_general_knowledge)
    result_holder: dict[str, Any] = {}

    def token_iterator():
        _require_api_key()
        history_list = history or []
        rewritten_question = question
        q = question
        if history_list:
            rewritten_question = _condense_question(question, history_list)
            q = rewritten_question

        if _is_weather_only_question(q):
            weather_result = _make_weather_only_node()({"lat": lat, "lon": lon})
            answer = weather_result["answer"]
            yield answer
            result_holder.update(
                {
                    "answer": answer,
                    "sources": weather_result["sources"],
                    "category": weather_result["category"],
                    "tpo_id": weather_result["tpo_id"],
                    "weather": weather_result["weather"],
                    "rewritten_question": rewritten_question,
                    "outfit": None,
                    "policy": None,
                    "size": None,
                    "general_knowledge": False,
                    "style": style,
                    "allow_general": effective_allow_general,
                    "gender": gender,
                    "size_missing": [],
                }
            )
            return

        category = _make_classify_node(chosen_db)({"question": q})["category"]

        weather = None
        if category != ["기타"] and _should_fetch_weather(q, category):
            weather = _make_weather_node()({"lat": lat, "lon": lon})["weather"]

        docs: list[Document] = []
        if category != ["기타"]:
            docs = _make_retrieve_node(chosen_db)(
                {"question": q, "category": category, "weather": weather, "style": style}
            )["docs"]

        body_info = _extract_body(q, body)
        size_requested = _wants_size_recommendation(q, body_info) or ("사이즈가이드" in category and "사이즈" in q and not any(x in q for x in ("교환", "환불", "반품")))
        is_coordi = _is_coordi_category(category)

        effective_gender, gender_conflict = _resolve_gender(q, gender)
        size_missing: list[str] = []
        size_info = None
        if size_requested:
            if gender_conflict:
                size_missing = ["성별(확인 필요)"]
            else:
                size_missing = _compute_size_missing(body_info, effective_gender)
            if not size_missing:
                size_info = _recommend_size(q, body_info, chosen_db, effective_gender)

        # 사이즈가이드 카테고리에서 키/몸무게 기반 사이즈 추천이 질문의 핵심이면, 일반 생성
        # 답변이 표에 없는 구간을 추측성으로 말할 수 있으므로 size 결과만으로 답을 구성합니다.
        pure_size_question = size_requested and "사이즈가이드" in category and not is_coordi
        if pure_size_question:
            answer = _format_size_answer(size_info, size_missing, gender_conflict)
            yield answer
            result_holder.update(
                {
                    "answer": answer,
                    "sources": _build_sources(docs) if docs else [],
                    "category": category,
                    "tpo_id": None,
                    "weather": weather,
                    "rewritten_question": rewritten_question,
                    "outfit": None,
                    "policy": None,
                    "size": size_info,
                    "general_knowledge": False,
                    "style": style,
                    "allow_general": effective_allow_general,
                    "gender": effective_gender,
                    "size_missing": size_missing,
                }
            )
            return

        if _has_legal_question(q) and _missing_requested_article(q, docs):
            answer = "요청하신 법률 조항은 자료에 없습니다. 고객센터 또는 공식 법령을 확인해 주세요."
            yield answer
            result_holder.update({"answer": answer, "sources": [], "category": category, "tpo_id": None, "weather": weather, "rewritten_question": rewritten_question, "outfit": None, "policy": None, "size": None, "general_knowledge": False, "style": style, "allow_general": effective_allow_general, "gender": effective_gender, "size_missing": size_missing})
            return

        insufficient = (bool(docs) and is_coordi and effective_allow_general and not _is_general_blocked(category)
                        and _needs_general_outfit(q, style, docs, weather))
        if category == ["기타"] or not docs or insufficient:
            if effective_allow_general and not _is_general_blocked(category):
                llm = _get_generate_llm()
                prompt = [
                    SystemMessage(content=GENERAL_SYSTEM_PROMPT),
                    HumanMessage(content=GENERAL_USER_TEMPLATE.format(question=_general_outfit_question(q, style, weather) if is_coordi else q)),
                ]
                pieces: list[str] = []
                try:
                    for chunk in llm.stream(prompt):
                        piece = chunk.content or ""
                        if piece:
                            pieces.append(piece)
                            yield piece
                except Exception as exc:
                    raise RuntimeError(
                        f"[OpenAI API(일반 지식 답변, 스트리밍)] 호출이 실패했습니다. "
                        f"원본 오류({type(exc).__name__}): {exc}"
                    ) from exc
                answer = "".join(pieces)
                result_holder.update(
                    {
                        "answer": answer,
                        "sources": [],
                        "category": category,
                        "tpo_id": None,
                        "weather": weather,
                        "rewritten_question": rewritten_question,
                        "outfit": _generate_general_outfit(q, style, weather, locked_colors, exclude) if is_coordi else None,
                        "policy": None,
                        "size": size_info,
                        "general_knowledge": True,
                        "style": style,
                        "allow_general": effective_allow_general,
                        "gender": effective_gender,
                        "size_missing": size_missing,
                    }
                )
                return

            answer = "자료에 없습니다. 고객센터에 문의해 주세요."
            yield answer
            result_holder.update(
                {
                    "answer": answer,
                    "sources": [],
                    "category": category,
                    "tpo_id": None,
                    "weather": weather,
                    "rewritten_question": rewritten_question,
                    "outfit": None,
                    "policy": None,
                    "size": size_info,
                    "general_knowledge": False,
                    "style": style,
                    "allow_general": effective_allow_general,
                    "gender": effective_gender,
                    "size_missing": size_missing,
                }
            )
            return

        llm = _get_generate_llm()
        context = _build_context(docs, weather)
        system_prompt = GENERATE_SYSTEM_PROMPT_COORDI if is_coordi else GENERATE_SYSTEM_PROMPT_INFO
        style_hint = f"\n선택한 스타일: {style}. 참고 문서에 근거하는 범위에서 이 스타일을 반영하세요." if is_coordi and style else ""
        prompt = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=GENERATE_USER_TEMPLATE.format(context=context, question=q) + style_hint),
        ]

        # 코디 카드(outfit/policy)는 답변 글과 같은 검색 결과(docs)만 쓰므로, 답변 글을 쓰는
        # 동안 미리 만들기 시작합니다. 답변이 거절("자료에 없습니다")로 끝나면 결과를 버립니다.
        outfit_future = None
        if is_coordi:
            outfit_future = _OUTFIT_EXECUTOR.submit(
                _build_outfit_and_policy, q, docs, weather, chosen_db, style, exclude, locked_colors
            )

        pieces: list[str] = []
        scope_prefix = _returns_scope_prefix(q, category)
        if scope_prefix:
            pieces.append(scope_prefix)
            yield scope_prefix
        try:
            for chunk in llm.stream(prompt):
                piece = chunk.content or ""
                if piece:
                    pieces.append(piece)
                    yield piece
        except Exception as exc:
            raise RuntimeError(
                f"[OpenAI API(답변 생성, 스트리밍)] 호출이 실패했습니다. "
                f"원본 오류({type(exc).__name__}): {exc}"
            ) from exc

        answer = "".join(pieces)
        tpo_id = None
        for doc in docs:
            if doc.metadata.get("tpo_id"):
                tpo_id = doc.metadata["tpo_id"]
                break

        # 구조화 JSON(outfit/policy)은 위에서 미리 시작해 둔 작업의 결과를 받습니다.
        outfit, policy = (None, None)
        if outfit_future is not None:
            if _is_refusal_answer(answer):
                outfit_future.cancel()
            else:
                outfit, policy = outfit_future.result()

        if size_requested and (size_info is None or size_missing):
            extra = "\n\n" + _format_size_answer(size_info, size_missing, gender_conflict)
            yield extra
            answer += extra

        result_holder.update(
            {
                "answer": answer,
                "outfit": outfit,
                "policy": policy,
                "size": size_info,
                "sources": _build_sources(docs),
                "category": category,
                "tpo_id": tpo_id,
                "weather": weather,
                "rewritten_question": rewritten_question,
                "general_knowledge": False,
                "style": style,
                "allow_general": effective_allow_general,
                "gender": effective_gender,
                "size_missing": size_missing,
            }
        )

    def get_result() -> dict:
        return dict(result_holder)

    return token_iterator(), get_result


if __name__ == "__main__":
    import sys

    try:
        _require_api_key()
    except RuntimeError as exc:
        print(str(exc))
        sys.exit(1)

    sample_question = "환불 기간이 어떻게 돼?"
    print(f"[예시 실행] 질문: {sample_question}")
    print(answer_question(sample_question))
