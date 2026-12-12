# -*- coding: utf-8 -*-
"""
오늘의 코디 - Streamlit 화면

src/rag.py 의 answer_question(question, lat=37.57, lon=126.98) -> dict 를 호출합니다.
아직 import 할 수 없거나 호출 중 예외가 나면, 같은 형식의 가짜(mock) 함수로 자동 전환되어
화면은 항상 정상적으로 동작합니다.

화면 조각은 src/ 아래로 나눠 두었습니다.
  - src/ui_outfit.py    : 코디 결과 카드
  - src/ui_wardrobe.py  : 홈 화면 "내 옷장" 카드 / 모두 보기
  - src/wardrobe_store.py : 옷장 파일 저장(user_data/wardrobe.json)
  - src/mock_answers.py : rag.py 를 못 쓸 때의 가짜 답변
  - src/shop_links.py   : 쇼핑몰 검색 링크
"""

import inspect
import itertools
import os
import re
import sys
import time
import uuid
from typing import Optional

import streamlit as st

# ----------------------------------------------------------------------
# src/ 아래 모듈(rag.py, config.py)은 내부에서 "import config" 처럼 src 폴더를
# 기준으로 절대 임포트를 하고 있어서, src 폴더 자체가 sys.path 에 있어야
# 정상적으로 불러올 수 있습니다. (src 파일은 건드리지 않습니다.)
# ----------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(PROJECT_ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from mock_answers import mock_answer_question, mock_outfit  # noqa: E402
from shop_links import NO_GENDER_PREFIX_ITEMS, SHOP_URLS, render_shop_links, shopping_items_for  # noqa: E402
from ui_wardrobe import render_saved_compact, wardrobe_dialog  # noqa: E402
from wardrobe_store import load_wardrobe  # noqa: E402

GENDER_OPTIONS = {"여성": "f", "남성": "m"}

# 위치를 못 받았을 때 쓰는 기본 좌표
DEFAULT_CITY = ("서울", 37.57, 126.98)

# history 로 전달할 최근 메시지 개수 (현재 질문 제외)
MAX_HISTORY_MESSAGES = 12

# size_missing 안내 문구용: 1팀이 돌려줄 수 있는 신체 정보 키 -> 한글 라벨.
# 모르는 키가 와도(1팀이 새 키를 추가해도) 그 값 그대로 보여주므로 앱이 깨지지 않습니다.
_SIZE_MISSING_LABELS = {
    "gender": "성별", "height": "키", "weight": "몸무게",
    "chest": "가슴둘레", "waist": "허리둘레", "hip": "엉덩이둘레",
}

# 참고 자료 미리보기 글자 수
SOURCE_PREVIEW_CHARS = 200


def _mask_secrets(text: Optional[str]) -> str:
    """오류 메시지에 sk-... 같은 API 키 형태 문자열이 섞여 있으면 마스킹합니다."""
    if not text:
        return ""
    return re.sub(r"sk-[A-Za-z0-9_-]{8,}", "sk-****(마스킹됨)", str(text))


try:
    from src.rag import answer_question as _real_answer_question

    _RAG_IMPORT_ERROR: Optional[str] = None
except Exception as _exc:  # 다른 팀 작업이 아직 끝나지 않았거나 의존 라이브러리가 없는 경우
    _real_answer_question = None
    _RAG_IMPORT_ERROR = f"{type(_exc).__name__}: {_exc}"

try:
    # answer_question_stream 은 나중에(1팀 작업) 추가될 수 있는 함수라서 따로 시도합니다.
    # 아직 없어도 에러 없이 None 으로 두고, 기존 answer_question 방식으로 동작합니다.
    from src.rag import answer_question_stream as _real_answer_question_stream
except Exception:
    _real_answer_question_stream = None

try:
    import config as _rag_config

    _VECTOR_DB_LABEL = getattr(_rag_config, "VECTOR_DB", "알 수 없음")
    _LLM_LABEL = getattr(_rag_config, "LLM_MODEL", "")
    _EMBEDDING_LABEL = getattr(_rag_config, "EMBEDDING_MODEL", "")
except Exception:
    _VECTOR_DB_LABEL = "알 수 없음"
    _LLM_LABEL = ""
    _EMBEDDING_LABEL = ""

try:
    import weather as _weather_mod
except Exception:
    _weather_mod = None

try:
    from streamlit_js_eval import get_geolocation as _get_geolocation

    _GEO_AVAILABLE = True
except Exception:
    _get_geolocation = None
    _GEO_AVAILABLE = False

# ----------------------------------------------------------------------
# 코디 결과 카드 화면 조각(2팀 자체 신규 파일). 항상 성공해야 하지만, 만약을 위해
# 실패해도 앱이 죽지 않고 카드만 안내문구로 대체되게 try/except 로 감쌉니다.
# ----------------------------------------------------------------------
try:
    from src.ui_outfit import render_outfit_card as _render_outfit_card
    from src.ui_outfit import render_size_info as _render_size_info
except Exception as _ui_outfit_exc:
    _render_outfit_card = None
    _render_size_info = None
    _UI_OUTFIT_IMPORT_ERROR: Optional[str] = f"{type(_ui_outfit_exc).__name__}: {_ui_outfit_exc}"
else:
    _UI_OUTFIT_IMPORT_ERROR = None

# 색상 고정용 팔레트 이름 (1팀 colors.py). 아직 없거나 형식이 다르면 기본 팔레트로 대체합니다.
try:
    import colors as _colors_mod

    _PALETTE_RAW = (
        getattr(_colors_mod, "PALETTE_NAMES", None)
        or getattr(_colors_mod, "PALETTE", None)
        or getattr(_colors_mod, "COLORS", None)
        or getattr(_colors_mod, "COLOR_NAMES", None)
    )
    if isinstance(_PALETTE_RAW, dict):
        _PALETTE_RAW = list(_PALETTE_RAW.keys())
    PALETTE_NAMES = list(_PALETTE_RAW) if isinstance(_PALETTE_RAW, (list, tuple)) and _PALETTE_RAW else None
except Exception:
    PALETTE_NAMES = None

if not PALETTE_NAMES:
    PALETTE_NAMES = [
        "차콜", "네이비", "블랙", "화이트", "그레이", "베이지",
        "브라운", "카키", "아이보리", "레드", "블루", "그린",
    ]

_USE_MOCK = _real_answer_question is None
_ANSWER_FUNC = _real_answer_question if not _USE_MOCK else mock_answer_question
# answer_question_stream 은 mock 모드에서는 쓰지 않습니다 (mock 은 스트리밍 버전이 없음).
_STREAM_FUNC = _real_answer_question_stream if not _USE_MOCK else None


# ----------------------------------------------------------------------
# rag.py 호출 / 결과 정리
# ----------------------------------------------------------------------
def _build_call_kwargs(
    func,
    lat: float,
    lon: float,
    history: Optional[list],
    style: Optional[str] = None,
    exclude: Optional[list] = None,
    locked_colors: Optional[dict] = None,
    body: Optional[dict] = None,
    allow_general: Optional[bool] = None,
    gender: Optional[str] = None,
) -> dict:
    """func 가 실제로 지원하는 인자(lat/lon/history/style/exclude/locked_colors/body/gender)만
    골라서 kwargs 로 돌려줍니다.

    inspect.signature 로 확인하므로, 해당 인자를 아직 지원하지 않는(1팀 수정 전) 함수를
    호출해도 TypeError 없이 그냥 그 인자를 빼고 호출하게 됩니다. 값이 None인 인자는
    (지원하더라도) 보내지 않습니다 - 예: body 를 비워두면 전달하지 않고, 성별을 선택하지
    않았으면(gender=None) 임의로 남성/여성을 골라 보내지 않습니다.
    """
    params = inspect.signature(func).parameters
    kwargs = {}
    if "lat" in params:
        kwargs["lat"] = lat
    if "lon" in params:
        kwargs["lon"] = lon
    if "history" in params:
        kwargs["history"] = history
    if "style" in params and style is not None:
        kwargs["style"] = style
    if "exclude" in params and exclude is not None:
        kwargs["exclude"] = exclude
    if "locked_colors" in params and locked_colors is not None:
        kwargs["locked_colors"] = locked_colors
    if "body" in params and body is not None:
        kwargs["body"] = body
    if "allow_general" in params and allow_general is not None:
        kwargs["allow_general"] = allow_general
    if "gender" in params and gender is not None:
        kwargs["gender"] = gender
    return kwargs


def _error_result(error: str) -> dict:
    return {
        "answer": "답변을 만드는 중 문제가 발생했습니다. 잠시 후 다시 시도해 주세요.",
        "sources": [],
        "category": None,
        "tpo_id": None,
        "weather": None,
        "error": error,
    }


def _category_list(category) -> list:
    if isinstance(category, list):
        return category
    if category:
        return [category]
    return []


def _fill_missing_outfit(result: dict) -> dict:
    """outfit/policy/size 키를 보장합니다.

    mock 모드(rag.py import 실패)에서 상황별코디/체형별코디 응답이면, 카드를 확인할 수 있도록
    mock outfit 으로 채웁니다. 실제 rag.py 를 쓰는 중에는 outfit 이 없어도 가짜 코디로 채우지
    않습니다(실제 답변 옆에 "(mock)" 코디 카드가 섞여 나오는 것을 막기 위함).
    """
    result.setdefault("policy", None)
    result.setdefault("size", None)
    if result.get("outfit"):
        return result
    if not _USE_MOCK:
        result["outfit"] = None
        return result
    category_list = _category_list(result.get("category"))
    if not (("상황별코디" in category_list) or ("체형별코디" in category_list)):
        result.setdefault("outfit", None)
        return result
    result["outfit"] = mock_outfit(result.get("tpo_id"), category_list)
    return result


def _normalize_result(result, answer_text: str = "") -> dict:
    """rag.py 결과에 화면이 쓰는 키가 모두 있게 맞춥니다."""
    if not isinstance(result, dict):
        return _error_result("answer_question() 결과가 dict 가 아닙니다.")
    result.setdefault("answer", answer_text or "")
    result.setdefault("sources", [])
    result.setdefault("category", None)
    result.setdefault("tpo_id", None)
    result.setdefault("weather", None)
    return _fill_missing_outfit(result)


def _track_outfit(result: dict) -> None:
    """이번 응답에 outfit 이 있었으면 "다른 코디 보기"의 exclude 누적용으로 기록합니다."""
    outfit = result.get("outfit")
    if outfit:
        st.session_state.setdefault("shown_outfits", []).append(outfit)


def _call_answer_question(question: str, lat: float, lon: float, history: Optional[list] = None, **options) -> dict:
    """
    _ANSWER_FUNC(실제 rag.py 또는 mock)를 안전하게 호출합니다.
    - 함수가 lat/lon/history/style/exclude/locked_colors/body/allow_general/gender 를
      받지 않는 버전이어도 동작하도록 시그니처를 확인합니다.
    - 어떤 예외가 나더라도 앱이 멈추지 않고 친절한 안내 메시지 + 오류 상세를 반환합니다.
    """
    try:
        result = _ANSWER_FUNC(question, **_build_call_kwargs(_ANSWER_FUNC, lat, lon, history, **options))
    except Exception as exc:
        return _error_result(f"{type(exc).__name__}: {exc}")
    return _normalize_result(result)


def _build_history(messages: list) -> list:
    """이번 질문 이전의 메시지들에서 role/content(assistant 는 answer 텍스트)만 뽑아,
    최근 MAX_HISTORY_MESSAGES 개까지만 history 로 돌려줍니다."""
    history = []
    for message in messages:
        if message.get("flow"):
            # 사이즈 추천 채팅 흐름의 묻고 답한 말은 최종 질문 문장에 이미 다 들어가므로 빼고 보냅니다.
            continue
        role = message.get("role")
        if role == "assistant":
            content = message.get("answer", message.get("content", ""))
        else:
            content = message.get("content", "")
        history.append({"role": role, "content": content})
    return history[-MAX_HISTORY_MESSAGES:]


# ----------------------------------------------------------------------
# 화면 구성 (다크 테마 · 가운데 정렬 홈 화면)
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="오늘의 코디 AI",
    page_icon=":material/checkroom:",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown("""
<style>
@media (max-width: 640px) {
    div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0.35rem; }
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        min-width: 0 !important; width: 0 !important; flex: 1 1 0 !important;
    }
}
/* 위치 조회(streamlit_js_eval) 컴포넌트는 보이지 않게만 숨기고 동작은 그대로 둡니다. */
.st-key-geo_probe { position: absolute; height: 0; overflow: hidden; visibility: hidden; }
[data-testid="stMainBlockContainer"] { padding-top: 1.5rem; }
/* 쇼핑 링크 카드: 마지막으로 누른 버튼만 포인트 색(다른 버튼을 누르면 그쪽으로 옮겨감) */
[class*="st-key-shop_"] a:focus,
[class*="st-key-shop_"] a:active {
    border-color: #D97757 !important; color: #D97757 !important;
    background: rgba(217, 119, 87, 0.12) !important; outline: none !important; box-shadow: none !important;
}
/* "옷장에 저장" 줄: 아이템 목록이 버튼 아래로 통째로 내려가지 않고, 버튼 오른쪽 남은 폭에서 줄바꿈 */
[class*="st-key-save_row_"] { flex-wrap: nowrap !important; }
[class*="st-key-save_row_"] > div:last-child { flex: 1 1 0 !important; min-width: 0 !important; }
/* 추천 이유 카드의 근거 칩: 작은 둥근 테두리 */
[class*="st-key-reason_src_"] a,
[class*="st-key-reason_src_"] button { min-height: 1.9rem; padding: 0.1rem 0.8rem; }
[class*="st-key-reason_src_"] a p,
[class*="st-key-reason_src_"] button p { font-size: 0.85rem; }
/* 입력창: 칸을 키우고 왼쪽 아래 안쪽에 체형 칩, 전송 버튼은 포인트 색 */
.st-key-home_input_box, .st-key-chat_input_box { position: relative; }
.st-key-home_input_box [data-testid="stChatInput"] > div,
.st-key-chat_input_box [data-testid="stChatInput"] > div { padding-bottom: 2.9rem; }
.st-key-home_input_box .st-key-body_chip,
.st-key-chat_input_box .st-key-body_chip { position: absolute; left: 0.85rem; bottom: 0.6rem; z-index: 5; width: auto; }
.st-key-body_chip [data-testid="stPopoverButton"] { min-height: 1.9rem; padding: 0.1rem 0.75rem; border-radius: 0.6rem; }
.st-key-body_chip [data-testid="stPopoverButton"] p { font-size: 0.82rem; }
[data-testid="stChatInputSubmitButton"] { background: #D97757 !important; color: #fff !important; border-radius: 0.6rem !important; }
[data-testid="stChatInputSubmitButton"]:disabled { opacity: 0.8; }
/* 추천 질문 칩: 둥근 사각형 */
.st-key-suggestion button { border-radius: 0.6rem !important; padding: 0.35rem 0.9rem !important; }
/* 홈 "모두 보기": 포인트 색 글자 */
.st-key-wardrobe_all button p { color: #D97757; }
/* 왼쪽 위 로고 버튼: 제목 크기 + 옷걸이 아이콘만 포인트 색 */
.st-key-home_logo button p { font-size: 1.3rem; font-weight: 600; }
.st-key-home_logo button [data-testid="stIconMaterial"] { font-size: 1.5rem; color: #D97757; }
</style>
""", unsafe_allow_html=True)

CONTENT_WIDTH = 860

# 홈 화면 추천 질문 칩: 라벨 -> 실제로 보낼 질문
# (상황·체형별 코디 칩은 고정 질문 대신, 상황·체형을 고르는 대화상자를 엽니다.)
SIZE_SUGGESTION = ":orange[:material/straighten:] 사이즈 추천"
COORDI_SUGGESTION = ":orange[:material/apparel:] 상황·체형별 코디"
CARE_SUGGESTION = ":orange[:material/local_laundry_service:] 소재별 세탁·보관법"
SUGGESTIONS = {
    COORDI_SUGGESTION: "겨울 면접 복장 추천해줘",
    SIZE_SUGGESTION: "내 체형에 맞는 사이즈 추천해줘",
    CARE_SUGGESTION: "니트 세탁법과 보관법 알려줘",
    ":orange[:material/sync_alt:] 교환·환불 정책": "단순변심으로 교환·환불하면 배송비는 누가 내나요?",
}

# 상황·체형별 코디 대화상자 선택지.
# 상황은 TPO 가이드(data/project_authored_tpo_guides.json)에 있는 5가지 + 직접 입력,
# 체형은 체형별 코디 자료(data_04)에서 다루는 고민들입니다. 라벨 -> 질문에 들어갈 표현.
COORDI_SITUATIONS = {
    "면접": "면접", "출근": "출근", "결혼식 하객": "결혼식 하객", "데이트": "데이트", "여행": "여행",
    "직접 입력": None,
}
COORDI_TODAY = "오늘 날씨 기준"
COORDI_SEASONS = [COORDI_TODAY, "봄", "여름", "가을", "겨울"]
BODY_SHAPES = {
    "키 작음": "키가 작은", "키 큼": "키가 큰", "마른 체형": "마른", "통통한 체형": "통통한",
    "상체 통통": "상체가 통통한", "하체 통통": "하체가 통통한", "어깨 좁음": "어깨가 좁은",
    "어깨 넓음": "어깨가 넓은", "배 나옴": "배가 나온", "다리 짧음": "다리가 짧은",
}

# 소재별 세탁·보관법 대화상자 선택지 (세탁·보관 자료 data_02 에서 다루는 옷·소재 위주).
# 라벨 -> 질문에 들어갈 표현 (None 이면 질문에 넣지 않음)
CARE_GARMENTS = {
    "니트·스웨터": "니트", "패딩": "패딩", "코트": "코트", "청바지": "청바지",
    "셔츠·블라우스": "셔츠", "티셔츠": "티셔츠", "원피스": "원피스", "정장·슬랙스": "정장",
    "가죽 자켓": "가죽 자켓", "직접 입력": None,
}
CARE_UNKNOWN_MATERIAL = "모르겠어요"
CARE_MATERIALS = {
    CARE_UNKNOWN_MATERIAL: None, "면": "면", "울": "울", "캐시미어": "캐시미어", "린넨": "린넨",
    "실크": "실크", "폴리에스터": "폴리에스터", "나일론": "나일론", "레이온": "레이온",
    "데님": "데님", "구스·덕다운": "다운", "가죽": "가죽", "스웨이드": "스웨이드",
}
CARE_TOPICS = ["세탁 방법", "건조 방법", "보관 방법", "얼룩 제거 방법"]
CARE_CONCERNS = {
    "물빠짐 걱정": "물이 빠질까 걱정돼요.",
    "줄어듦 걱정": "줄어들까 걱정돼요.",
    "보풀·늘어남": "보풀이 생기거나 늘어났어요.",
    "계절 보관 예정": "다음 계절까지 오래 보관할 거예요.",
    "세탁기로 빨고 싶음": "가능하면 세탁기로 빨고 싶어요.",
}

# 사이즈 추천 채팅 흐름 (성별 → 평소 상의 → 평소 하의 → 키·몸무게 → 사이즈 답변 → 코디).
# 상의는 사이즈표의 "한국 상의 사이즈" 표기, 하의는 "한국 허리(인치)" 표기에 맞춘 선택지입니다.
# 버튼 라벨 -> 질문에 들어갈 값
SIZE_FLOW_UNKNOWN = "모르겠어요"
SIZE_FLOW_TOPS = {
    "여성": {"44 (XS)": "44(85)", "55 (S)": "55(90)", "66 (M)": "66(95)", "77 (L)": "77(100)", "88 (XL)": "88(105)"},
    "남성": {"90 (S)": "90", "95 (M)": "95", "100 (L)": "100", "105 (XL)": "105", "110 (XXL)": "110"},
}
SIZE_FLOW_WAISTS = {
    "여성": [str(i) for i in range(23, 31)],
    "남성": [str(i) for i in range(28, 37)],
}
SIZE_FLOW_HINT = "버튼을 누르거나 아래 입력창에 직접 써서 답해도 돼요."

# 체형 정보/설정 위젯 기본값. 홈 화면과 대화 화면에서 위젯 위치가 바뀌어도 값이
# 유지되도록, 위젯에 value/index 를 주지 않고 session_state 로만 초기값을 관리합니다.
_WIDGET_DEFAULTS = {
    "gender": None,
    "height_sel": "선택 안 함",
    "weight_sel": "선택 안 함",
    "chest": 0,
    "waist": 0,
    "hip": 0,
    "preferred_style": None,
    "allow_general": True,
    "allow_images": True,
    # 상황·체형별 코디 대화상자 (대화상자를 닫았다 열어도 마지막 선택을 기억)
    "coordi_situation": None,
    "coordi_custom": "",
    "coordi_season": COORDI_TODAY,
    "coordi_shapes": [],
    "coordi_gender": None,
    # 소재별 세탁·보관법 대화상자
    "care_garment": None,
    "care_custom": "",
    "care_material": CARE_UNKNOWN_MATERIAL,
    "care_topics": ["세탁 방법", "보관 방법"],
    "care_concerns": [],
}
for _key, _default in _WIDGET_DEFAULTS.items():
    if _key in st.session_state:
        # 위젯이 한 번 안 그려져도 값이 지워지지 않게 다시 대입합니다(Streamlit 권장 방식).
        st.session_state[_key] = st.session_state[_key]
    else:
        st.session_state[_key] = _default

if "messages" not in st.session_state:
    st.session_state.messages = []
if "shown_outfits" not in st.session_state:
    st.session_state["shown_outfits"] = []
if "wardrobe" not in st.session_state:
    # 저장해 둔 옷장(user_data/wardrobe.json)을 세션 시작 때 한 번 불러옵니다.
    st.session_state.wardrobe = load_wardrobe()

# --- 위치: 한 번 받으면 session_state 에 저장하고, 그 뒤로는 위치 컴포넌트를 다시 그리지 않습니다.
# (컴포넌트가 값을 보낼 때마다 화면 전체가 다시 실행되기 때문에, 계속 그리면 답변 생성이
#  중간에 끊기는 원인이 됩니다.)
# 위치 컴포넌트 자리는 항상 만들어 둡니다(화면 구조가 매번 같아야 이전 화면이 흐리게 남지 않음).
# 답변을 만드는 중에는 컴포넌트를 그리지 않습니다(값이 도착하면 생성이 끊기기 때문).
_geo_slot = st.container(key="geo_probe")
if _GEO_AVAILABLE and "geo" not in st.session_state and "pending_prompt" not in st.session_state:
    try:
        with _geo_slot:
            _loc = _get_geolocation()
        if isinstance(_loc, dict):
            _coords = _loc.get("coords") or {}
            if _coords.get("latitude") is not None and _coords.get("longitude") is not None:
                st.session_state.geo = (_coords["latitude"], _coords["longitude"])
            else:
                st.session_state.geo = None  # 위치 권한 거부 등: 기본 도시로 계속 진행
    except Exception:
        st.session_state.geo = None

if st.session_state.get("geo"):
    lat, lon = st.session_state.geo
    _location_label = "현재 위치"
else:
    _location_label, lat, lon = DEFAULT_CITY


@st.cache_data(ttl=600, max_entries=20, show_spinner=False)
def _header_weather(lat_r: float, lon_r: float) -> Optional[dict]:
    """헤더 날씨 표시용. 10분 동안 캐시하고, 실패하면 None."""
    if _weather_mod is None:
        return None
    try:
        return _weather_mod.get_weather(lat_r, lon_r)
    except Exception:
        return None


# --- 질문 보내기 ------------------------------------------------------
# 보낸 질문은 pending_prompt({"id","text",...})에 넣어 두고, 답변이 저장되면 지웁니다.
# 실행이 중간에 다시 시작돼도 같은 id 의 질문은 한 번만 대화에 들어가고 답변은 이어서 만듭니다.
def _queue_prompt(text: str, **extra) -> bool:
    """새 질문을 대기열에 넣습니다. 이미 처리 중인 질문이 있으면 무시하고 False."""
    text = (text or "").strip()
    if not text or "pending_prompt" in st.session_state:
        return False
    st.session_state.pending_prompt = {"id": uuid.uuid4().hex, "text": text, **extra}
    return True


def _is_busy() -> bool:
    """답변을 만드는 중인지(대기열에 처리 중인 질문이 있는지)."""
    return "pending_prompt" in st.session_state


_BODY_KEYS = ("gender", "height_sel", "weight_sel", "chest", "waist", "hip")


def _reset_body() -> None:
    """체형 정보(성별·키·몸무게·둘레)만 처음 상태로 되돌립니다. 선호 스타일과 설정은 그대로 둡니다."""
    for key in _BODY_KEYS:
        st.session_state[key] = _WIDGET_DEFAULTS[key]


def _reset_chat() -> None:
    st.session_state.messages = []
    st.session_state["shown_outfits"] = []
    st.session_state.pop("pending_prompt", None)
    st.session_state.pop("chat_id", None)
    st.session_state.pop("size_flow", None)


# --- 대화 기록: 이 브라우저 세션 동안만 보관합니다(새로고침하면 사라짐) ---------------
_HISTORY_LIMIT = 20


def _archive_chat() -> None:
    """지금 대화를 대화 기록 맨 위에 저장합니다(같은 대화면 덮어씀). 대화가 없으면 아무것도 안 함."""
    messages = [m for m in st.session_state.messages if m.get("role") in ("user", "assistant")]
    if not any(m.get("role") == "assistant" for m in messages):
        return
    first_question = next((m.get("content") for m in messages if m.get("role") == "user"), "") or "대화"
    chat_id = st.session_state.get("chat_id") or uuid.uuid4().hex
    entry = {
        "id": chat_id,
        "title": first_question if len(first_question) <= 28 else first_question[:27] + "…",
        "messages": list(st.session_state.messages),
        "shown_outfits": list(st.session_state.get("shown_outfits", [])),
        "time": time.strftime("%H:%M"),
    }
    history = [h for h in st.session_state.setdefault("chat_history", []) if h["id"] != chat_id]
    st.session_state.chat_history = ([entry] + history)[:_HISTORY_LIMIT]


# 체형·대화 기록·설정 팝오버. Streamlit 은 화면을 다시 그려도 열린 팝오버를 그대로 열어 두기
# 때문에, 팝오버가 열린 채로 추천 질문 칩을 누르면 대화상자(또는 대화 화면)와 겹쳐 보였습니다.
# 대화상자를 열거나 질문을 보내거나 화면을 바꿀 때는 먼저 팝오버를 닫습니다.
# (위젯 상태를 바꾸는 것이므로 반드시 on_click/on_change 같은 콜백 안에서만 호출합니다.)
_POPOVER_KEYS = ("body_chip", "history_menu", "settings_menu")


def _close_popovers() -> None:
    for key in _POPOVER_KEYS:
        st.session_state[key] = False


def _new_chat() -> None:
    """지금 대화를 기록에 남기고 홈(새 대화)으로 갑니다."""
    _close_popovers()
    _archive_chat()
    _reset_chat()


def _open_chat(chat_id: str) -> None:
    """대화 기록에서 고른 대화를 다시 엽니다(지금 대화는 먼저 기록에 남김)."""
    _close_popovers()
    _archive_chat()
    entry = next((h for h in st.session_state.get("chat_history", []) if h["id"] == chat_id), None)
    if entry is None:
        return
    _reset_chat()
    st.session_state.messages = list(entry["messages"])
    st.session_state["shown_outfits"] = list(entry["shown_outfits"])
    st.session_state.chat_id = chat_id


def _on_home_submit() -> None:
    _close_popovers()
    _queue_prompt(st.session_state.get("home_input"))


def _on_chat_submit() -> None:
    _close_popovers()
    if st.session_state.get("size_flow"):
        # 사이즈 추천 채팅 흐름 중이면 입력한 글을 지금 질문에 대한 답으로 받습니다.
        _size_flow_text(st.session_state.get("chat_input") or "")
        return
    _queue_prompt(st.session_state.get("chat_input"))


def _on_suggestion() -> None:
    selected = st.session_state.get("suggestion")
    if not selected:
        return
    st.session_state.suggestion = None
    _close_popovers()
    if selected == COORDI_SUGGESTION:
        # 고정 질문을 보내지 않고, 상황·체형을 고르는 대화상자를 엽니다.
        # 성별은 입력창 '체형'에서 이미 고른 값을 처음 값으로 씁니다.
        st.session_state.coordi_gender = st.session_state.gender
        st.session_state.show_dialog = "coordi"
        return
    if selected == CARE_SUGGESTION:
        # 어떤 옷·소재인지 먼저 물어보는 대화상자를 엽니다.
        st.session_state.show_dialog = "care"
        return
    if selected == SIZE_SUGGESTION:
        # 고정 질문 대신, 채팅으로 평소 사이즈·신체 정보를 가볍게 묻고 나서 답합니다.
        _start_size_flow()
        return
    _queue_prompt(SUGGESTIONS[selected])


# ----------------------------------------------------------------------
# 사이즈 추천 채팅 흐름
# size_flow = {"step": "gender"|"top"|"bottom"|"body", "gender", "top", "bottom"}
# top/bottom 은 아직 안 물었으면 None, "모르겠어요"면 "" 입니다.
# 묻고 답한 말은 messages 에 flow 표시를 달아 넣습니다(화면에는 보이고, rag.py 로 보내는
# history 에서는 빠짐). 마지막에 모은 정보로 질문 하나를 만들어 보내고, 사이즈 답변이 끝나면
# 같은 성별로 코디 추천 질문을 이어서 보냅니다.
# ----------------------------------------------------------------------
def _flow_say(text: str) -> None:
    st.session_state.messages.append({"role": "assistant", "content": text, "answer": text, "flow": "size"})


def _flow_user(text: str) -> None:
    st.session_state.messages.append({"role": "user", "content": text, "flow": "size"})


def _size_flow_ask(step: str, prefix: str = "") -> None:
    flow = st.session_state.size_flow
    flow["step"] = step
    if step == "gender":
        question = "먼저 성별을 알려주세요."
    elif step == "top":
        question = "평소 **상의**는 어떤 사이즈를 입으세요?"
    elif step == "bottom":
        question = "**하의**는요? 평소 입는 허리 사이즈(인치)를 알려주세요."
    else:
        # 키·몸무게 칸은 입력창 '체형'에 이미 넣어 둔 값으로 시작합니다.
        st.session_state.sf_height = st.session_state.height_sel
        st.session_state.sf_weight = st.session_state.weight_sel
        if flow.get("top") or flow.get("bottom"):
            question = "마지막으로 **키와 몸무게**도 알려주시면 더 정확해요. 모르시면 그냥 '사이즈 추천받기'를 눌러 주세요."
        else:
            question = "평소 사이즈를 모르시면 **키와 몸무게**로 찾아볼게요. 둘 다 알려주세요."
    _flow_say(prefix + question)


def _start_size_flow() -> None:
    st.session_state.size_flow = {"step": None, "gender": st.session_state.gender, "top": None, "bottom": None}
    _flow_user("사이즈 추천받고 싶어요")
    intro = "좋아요! 가볍게 몇 가지만 여쭤볼게요.\n\n"
    if st.session_state.gender:
        _size_flow_ask("top", intro)
    else:
        _size_flow_ask("gender", intro)


def _size_flow_needs_body(flow: dict) -> bool:
    """평소 사이즈를 둘 다 모르면 키·몸무게가 꼭 있어야 사이즈표에서 찾을 수 있습니다."""
    return not (flow.get("top") or flow.get("bottom"))


def _size_flow_answer(value: str, label: str) -> None:
    """성별/상의/하의 단계의 답을 받고 다음 질문으로 넘어갑니다."""
    flow = st.session_state.size_flow
    _flow_user(label)
    if flow["step"] == "gender":
        flow["gender"] = value
        st.session_state.gender = value  # 입력창 '체형'에도 반영
        _size_flow_ask("top")
    elif flow["step"] == "top":
        flow["top"] = value
        _size_flow_ask("bottom")
    elif flow["step"] == "bottom":
        flow["bottom"] = value
        _size_flow_ask("body")


def _on_size_flow_pick(key: str) -> None:
    """빠른 답 버튼(pills)을 눌렀을 때."""
    label = st.session_state.get(key)
    flow = st.session_state.get("size_flow")
    if not label or not flow:
        return
    if flow["step"] == "top":
        value = SIZE_FLOW_TOPS.get(flow["gender"], {}).get(label, "")
    elif flow["step"] == "bottom":
        value = "" if label == SIZE_FLOW_UNKNOWN else label
    else:
        value = label
    _size_flow_answer(value, label)


def _size_flow_text(text: str) -> None:
    """흐름 중 입력창에 직접 쓴 답을 지금 단계에 맞게 읽습니다."""
    text = text.strip()
    flow = st.session_state.get("size_flow")
    if not text or not flow:
        return
    step = flow["step"]
    if step == "gender":
        gender = "여성" if "여" in text else "남성" if "남" in text else None
        if gender is None:
            _flow_user(text)
            _flow_say("사이즈표가 성별로 나뉘어 있어서 성별이 필요해요. **여성**과 **남성** 중에서 알려주세요.")
            return
        _size_flow_answer(gender, text)
    elif step == "top":
        _size_flow_answer("" if "모르" in text else text.replace(" ", "")[:12], text)
    elif step == "bottom":
        if "모르" in text:
            value = ""
        else:
            digits = re.search(r"\d{2}", text)
            value = digits.group() if digits else text.replace(" ", "")[:12]
        _size_flow_answer(value, text)
    else:
        height = weight = None
        m = re.search(r"(\d{3})\s*(?:cm|센티)", text) or re.search(r"(?<!\d)(1\d{2})(?!\d)", text)
        if m and 140 <= int(m.group(1)) <= 200:
            height = int(m.group(1))
        rest = text.replace(m.group(0), " ") if m else text
        m = re.search(r"(\d{2,3})\s*(?:kg|킬로)", rest) or re.search(r"(?<!\d)(\d{2,3})(?!\d)", rest)
        if m and 30 <= int(m.group(1)) <= 150:
            weight = int(m.group(1))
        if _size_flow_needs_body(flow) and not (height and weight):
            _flow_user(text)
            _flow_say("평소 사이즈를 모르시면 키와 몸무게가 둘 다 필요해요. '160cm 52kg'처럼 알려주세요.")
            return
        _size_flow_finish(height, weight, text)


def _on_size_flow_body_submit() -> None:
    height = st.session_state.get("sf_height")
    weight = st.session_state.get("sf_weight")
    height = None if height in (None, "선택 안 함") else height
    weight = None if weight in (None, "선택 안 함") else weight
    label = " · ".join(x for x in (f"{height}cm" if height else "", f"{weight}kg" if weight else "") if x)
    _size_flow_finish(height, weight, label or "키·몸무게는 건너뛸게요")


def _build_size_flow_question(flow: dict, height, weight) -> str:
    parts = [f"{flow['gender']}이에요."]
    if flow.get("top"):
        parts.append(f"평소 상의는 {flow['top']} 사이즈를 입어요.")
    else:
        parts.append("상의 사이즈는 잘 모르겠어요.")
    bottom = flow.get("bottom")
    if bottom and bottom.isdigit():
        parts.append(f"하의는 허리 {bottom}인치를 입어요.")
    elif bottom:
        parts.append(f"하의는 {bottom} 사이즈를 입어요.")
    else:
        parts.append("하의 사이즈는 잘 모르겠어요.")
    body_text = ", ".join(x for x in (f"키 {height}cm" if height else "", f"몸무게 {weight}kg" if weight else "") if x)
    if body_text:
        parts.append(f"{body_text}이에요.")
    parts.append("저에게 맞는 상의·하의 사이즈를 추천해줘.")
    return " ".join(parts)


def _size_flow_finish(height, weight, label: str) -> None:
    """모은 정보로 사이즈 질문을 보내고, 답변이 끝나면 코디 추천 질문을 이어서 보내게 합니다."""
    flow = st.session_state.pop("size_flow")
    if height:
        st.session_state.height_sel = height  # 입력창 '체형'에도 반영
    if weight:
        st.session_state.weight_sel = weight
    coordi = {
        "text": f"{flow['gender']}이에요. 오늘 날씨에 맞는 데일리 코디 추천해줘.",
        "display": "추천받은 사이즈로 입을 코디도 보여줘",
        # 사이즈는 방금 답했으니, 코디 질문에서는 체형 수치와 이전 대화를 넘기지 않아
        # 사이즈 추천이 한 번 더 붙지 않게 합니다.
        "no_body": True,
        "no_history": True,
    }
    _queue_prompt(_build_size_flow_question(flow, height, weight), display=label, then=coordi)


def _cancel_size_flow() -> None:
    st.session_state.pop("size_flow", None)
    _flow_say("사이즈 추천을 그만뒀어요. 궁금한 게 있으면 편하게 물어보세요.")


def _render_size_flow_controls(msg_idx: int) -> None:
    """흐름의 마지막 질문 말풍선 안에 빠른 답 버튼(또는 키·몸무게 칸)을 그립니다."""
    flow = st.session_state.size_flow
    step = flow["step"]
    if step == "body":
        with st.container(horizontal=True):
            st.selectbox("키 (cm)", ["선택 안 함"] + list(range(140, 201)), key="sf_height")
            st.selectbox("몸무게 (kg)", ["선택 안 함"] + list(range(30, 151)), key="sf_weight")
        ready = not _size_flow_needs_body(flow) or (
            st.session_state.sf_height != "선택 안 함" and st.session_state.sf_weight != "선택 안 함"
        )
        st.button(
            "사이즈 추천받기", type="primary", icon=":material/straighten:", key=f"sf_submit_{msg_idx}",
            disabled=not ready, on_click=_on_size_flow_body_submit,
        )
    else:
        if step == "gender":
            options = list(GENDER_OPTIONS)
        elif step == "top":
            options = list(SIZE_FLOW_TOPS.get(flow["gender"], {})) + [SIZE_FLOW_UNKNOWN]
        else:
            options = SIZE_FLOW_WAISTS.get(flow["gender"], []) + [SIZE_FLOW_UNKNOWN]
        key = f"sf_pick_{msg_idx}"
        st.pills("빠른 답", options, key=key, label_visibility="collapsed", on_change=_on_size_flow_pick, args=(key,))
    with st.container(horizontal=True, vertical_alignment="center"):
        st.caption(SIZE_FLOW_HINT)
        st.button("그만두기", type="tertiary", key=f"sf_cancel_{msg_idx}", on_click=_cancel_size_flow)


def _body_summary() -> str:
    parts = []
    if st.session_state.gender:
        parts.append(st.session_state.gender)
    if st.session_state.height_sel != "선택 안 함":
        parts.append(f"{st.session_state.height_sel}cm")
    if st.session_state.weight_sel != "선택 안 함":
        parts.append(f"{st.session_state.weight_sel}kg")
    return "체형: " + " · ".join(parts) if parts else "체형 입력"


def _render_body_chip() -> None:
    """입력창 왼쪽 아래 안쪽의 체형 칩(누르면 체형 입력 팝오버).

    답변을 만드는 중에는 잠급니다. (값을 바꾸면 화면이 다시 실행되면서 진행 중인
    답변 생성이 끊기고 처음부터 다시 돌아 API 를 두 번 쓰게 되기 때문입니다.)
    """
    with st.popover(_body_summary(), icon=":material/accessibility_new:", help="체형 정보", disabled=_is_busy(), key="body_chip", on_change="rerun"):
        # 사용자가 직접 고르기 전까지는 아무 것도 선택되지 않은 상태(None)로 둡니다.
        # (성별을 밝히지 않은 질문에 임의로 남성/여성을 추정해 rag.py 에 보내지 않기 위함.)
        st.segmented_control("성별", list(GENDER_OPTIONS), key="gender")
        st.selectbox("키 (cm)", ["선택 안 함"] + list(range(140, 201)), key="height_sel")
        st.selectbox("몸무게 (kg)", ["선택 안 함"] + list(range(30, 151)), key="weight_sel")
        st.number_input("가슴둘레 (cm)", min_value=0, step=1, key="chest")
        st.number_input("허리둘레 (cm)", min_value=0, step=1, key="waist")
        st.number_input("엉덩이둘레 (cm)", min_value=0, step=1, key="hip")
        st.caption("사이즈 추천은 성별과 가슴·허리·엉덩이 둘레를 기준으로 합니다.")
        st.pills("선호 스타일", ["캐주얼", "미니멀", "포멀", "스트릿"], key="preferred_style")
        has_body = any(st.session_state[key] != _WIDGET_DEFAULTS[key] for key in _BODY_KEYS)
        st.button(
            "체형 초기화", icon=":material/restart_alt:", width="stretch", key="reset_body",
            on_click=_reset_body, disabled=not has_body, help="성별·키·몸무게·둘레 입력을 모두 지웁니다",
        )


def _render_input(key: str, placeholder: str, on_submit) -> None:
    """질문 입력창 + (입력창 안 왼쪽 아래에 겹쳐 놓은) 체형 칩."""
    with st.container(key=f"{key}_box"):
        # 답변을 만드는 동안에는 입력을 막아, 새 질문이 진행 중인 답변을 끊지 않게 합니다.
        st.chat_input(placeholder, key=key, on_submit=on_submit, submit_mode="disable")
        _render_body_chip()


def _render_header_menu() -> None:
    """헤더 오른쪽: 새 대화 · 대화 기록 · 설정."""
    busy = _is_busy()
    st.button("새 대화", icon=":material/chat_bubble:", type="tertiary", key="new_chat", on_click=_new_chat,
              help="지금 대화를 '대화 기록'에 남기고 새로 시작합니다")
    with st.popover("대화 기록", icon=":material/history:", type="tertiary", disabled=busy, key="history_menu", on_change="rerun"):
        history = st.session_state.get("chat_history", [])
        if not history:
            st.caption("아직 지난 대화가 없어요. '새 대화'를 누르면 지금 대화가 여기에 남아요.")
        for entry in history:
            st.button(
                f"{entry['title']}  ·  {entry['time']}", key=f"history_{entry['id']}", type="tertiary",
                icon=":material/chat:", on_click=_open_chat, args=(entry["id"],),
            )
        st.caption("대화 기록은 이 창을 새로고침하거나 닫으면 사라집니다.")
    with st.popover("설정", icon=":material/settings:", type="tertiary", disabled=busy, key="settings_menu", on_change="rerun"):
        st.toggle(
            "AI 일반 지식 허용", key="allow_general",
            help="켜면 자료에 없는 코디·세탁 질문을 AI 일반 지식으로 답합니다. 교환·환불, 사이즈 수치는 항상 자료 기반입니다.",
        )
        st.toggle("코디 사진 생성", key="allow_images")
        st.caption(f"{str(_VECTOR_DB_LABEL).capitalize()} RAG · 코디 이미지 생성 {'ON' if st.session_state.allow_images else 'OFF'}")


def _build_coordi_question() -> str:
    """상황·체형별 코디 대화상자에서 고른 값으로 질문 문장을 만듭니다.

    상황도 체형 고민도 없으면 빈 문자열(보낼 수 없음)입니다.
    "오늘 날씨 기준"이면 질문에 "오늘"을 넣어, rag.py 가 현재 날씨를 조회하고
    계절이 맞는 TPO 가이드를 우선하게 합니다.
    """
    choice = st.session_state.coordi_situation
    if choice == "직접 입력":
        situation = (st.session_state.coordi_custom or "").strip()
    else:
        situation = COORDI_SITUATIONS.get(choice) or ""
    shapes = [BODY_SHAPES[s] for s in (st.session_state.coordi_shapes or []) if s in BODY_SHAPES]
    if not situation and not shapes:
        return ""

    gender = st.session_state.coordi_gender
    if shapes:
        intro = f"{gender}이고 " if gender else ""
        intro += f"{', '.join(shapes)} 체형이에요. "
    else:
        intro = f"{gender}이에요. " if gender else ""

    season = st.session_state.coordi_season or COORDI_TODAY
    when = "오늘 날씨에 맞는" if season == COORDI_TODAY else season
    target = f"{when} {situation} 코디" if situation else f"{when} 코디"
    ask = "를 제 체형에 맞게 추천해줘" if shapes else " 추천해줘"
    return intro + target + ask


def _submit_coordi(question: str) -> None:
    """대화상자의 "코디 추천받기": 고른 성별을 입력창 '체형'에도 반영하고 질문을 보냅니다."""
    st.session_state.gender = st.session_state.coordi_gender
    _queue_prompt(question)


@st.dialog("상황·체형별 코디", width="medium", icon=":material/apparel:")
def _coordi_dialog() -> None:
    st.pills("어떤 상황에 입을 옷인가요?", list(COORDI_SITUATIONS), key="coordi_situation")
    if st.session_state.coordi_situation == "직접 입력":
        st.text_input(
            "상황 직접 입력", key="coordi_custom", placeholder="예) 등산, 졸업식, 소개팅",
            label_visibility="collapsed",
        )
    st.pills("계절", COORDI_SEASONS, key="coordi_season", required=True)
    if st.session_state.coordi_season == COORDI_TODAY:
        wx = _header_weather(round(lat, 2), round(lon, 2))
        if wx and wx.get("temp") is not None:
            st.caption(f"{_location_label} {round(wx['temp'])}°C · {wx.get('label', '')} 기준으로 추천해요.")
    st.pills("체형 고민 (여러 개 선택 가능)", list(BODY_SHAPES), selection_mode="multi", key="coordi_shapes")
    st.segmented_control("성별", list(GENDER_OPTIONS), key="coordi_gender")
    st.caption("키·몸무게·둘레 치수는 입력창 안의 '체형'에서 입력할 수 있어요.")

    question = _build_coordi_question()
    if question:
        st.info(question, icon=":material/chat:")
    else:
        st.caption("상황이나 체형 고민을 하나 이상 골라 주세요.")
    if st.button(
        "코디 추천받기", type="primary", width="stretch", key="coordi_submit",
        disabled=not question, on_click=_submit_coordi, args=(question,),
    ):
        st.rerun()


def _build_care_question() -> str:
    """소재별 세탁·보관법 대화상자에서 고른 값으로 질문 문장을 만듭니다.

    옷 종류와 궁금한 항목(세탁/건조/보관/얼룩)이 있어야 보낼 수 있습니다(아니면 빈 문자열).
    """
    choice = st.session_state.care_garment
    if choice == "직접 입력":
        garment = (st.session_state.care_custom or "").strip()
    else:
        garment = CARE_GARMENTS.get(choice) or ""
    topics = [t for t in CARE_TOPICS if t in (st.session_state.care_topics or [])]
    if not garment or not topics:
        return ""

    material = CARE_MATERIALS.get(st.session_state.care_material)
    subject = f"{material} {garment}" if material else garment
    last = topics[-1][-1]
    # 마지막 글자에 받침이 있으면 "을", 없으면 "를" (예: 보관 방법을 / 세탁하기를)
    particle = "을" if "가" <= last <= "힣" and (ord(last) - ord("가")) % 28 else "를"
    if len(topics) == 1:
        question = f"{subject}의 {topics[0]}{particle} 알려줘."
    else:
        question = f"{subject}의 {', '.join(topics)}{particle} 항목별로 나눠서 알려줘."
    if not material:
        question += " 소재는 잘 모르겠어요."
    concerns = [CARE_CONCERNS[c] for c in CARE_CONCERNS if c in (st.session_state.care_concerns or [])]
    if concerns:
        question += " " + " ".join(concerns)
    return question


@st.dialog("소재별 세탁·보관법", width="medium", icon=":material/local_laundry_service:")
def _care_dialog() -> None:
    st.pills("어떤 옷인가요?", list(CARE_GARMENTS), key="care_garment")
    if st.session_state.care_garment == "직접 입력":
        st.text_input(
            "옷 직접 입력", key="care_custom", placeholder="예) 후드티, 트렌치코트, 수영복",
            label_visibility="collapsed",
        )
    st.pills("소재는 무엇인가요?", list(CARE_MATERIALS), key="care_material", required=True)
    if st.session_state.care_material == CARE_UNKNOWN_MATERIAL:
        st.caption("옷 안쪽의 케어 라벨(세탁 기호 택)에서 소재를 확인할 수 있어요.")
    st.pills("무엇이 궁금하세요? (여러 개 선택 가능)", CARE_TOPICS, selection_mode="multi", key="care_topics")
    st.pills("옷 상태나 고민이 있나요? (선택)", list(CARE_CONCERNS), selection_mode="multi", key="care_concerns")

    question = _build_care_question()
    if question:
        st.info(question, icon=":material/chat:")
    elif not st.session_state.care_topics:
        st.caption("궁금한 항목을 하나 이상 골라 주세요.")
    else:
        st.caption("어떤 옷인지 골라 주세요.")
    if st.button(
        "세탁·보관법 알아보기", type="primary", width="stretch", key="care_submit",
        disabled=not question, on_click=_queue_prompt, args=(question,),
    ):
        st.rerun()


def _read_body_state():
    """체형 정보 위젯 값(session_state)을 rag.py 호출용 값으로 바꿉니다."""
    gender_selected = st.session_state.gender
    # 이미지 생성/쇼핑 검색어처럼 "표시용"으로만 쓰는 gender_label 은 선택 전에는 "여성"이 기본값입니다.
    gender_label = gender_selected or "여성"
    body = {}
    if st.session_state.height_sel != "선택 안 함":
        body["height"] = st.session_state.height_sel
    if st.session_state.weight_sel != "선택 안 함":
        body["weight"] = st.session_state.weight_sel
    # 0(또는 미입력)은 "입력 안 함"으로 보고, 임의로 기본 치수를 채우지 않습니다.
    for part in ("chest", "waist", "hip"):
        if st.session_state[part]:
            body[part] = st.session_state[part]
    return gender_selected, gender_label, GENDER_OPTIONS[gender_label], body or None


# 대화가 없으면 홈 화면, 있으면(또는 방금 질문을 보냈으면) 대화 화면입니다.
_HOME_MODE = not st.session_state.messages and "pending_prompt" not in st.session_state

# --- 상단 헤더: 로고(누르면 홈) · 모델 배지 / 날씨 · 새 대화 · 대화 기록 · 설정 -------
with st.container(horizontal=True, vertical_alignment="center"):
    st.button(
        "오늘의 코디 AI", icon=":material/checkroom:", type="tertiary",
        key="home_logo", help="홈으로 (지금 대화는 '대화 기록'에 남습니다)", on_click=_new_chat,
    )
    st.badge(" · ".join(x for x in (f"{str(_VECTOR_DB_LABEL).capitalize()} RAG", _LLM_LABEL) if x), color="gray")
    st.space("stretch")
    _wx = _header_weather(round(lat, 2), round(lon, 2))
    if _wx and _wx.get("temp") is not None:
        _wx_text = f"{_location_label} {round(_wx['temp'])}°C {_wx.get('desc', '')}".strip()
        if _wx.get("label"):
            _wx_text += f" · {_wx['label']}"
        st.markdown(f":gray[:material/cloud: {_wx_text}]", width="content")
        st.markdown('<span style="color:#3A3936">|</span>', unsafe_allow_html=True, width="content")
    _render_header_menu()
st.divider()

if _USE_MOCK:
    st.warning(f"현재 가짜(mock) 답변 모드입니다. (원인: {_mask_secrets(_RAG_IMPORT_ERROR)})")

# 가운데 고정 폭 본문 영역.
# 대화 화면에서는 본문 앞에 빈 요소를 하나 두어, 홈 화면 본문이 있던 자리를 "다른 종류의 요소"로
# 즉시 바꿉니다. Streamlit 은 같은 자리에 같은 종류(컨테이너)가 오면 이전 내용을 실행이 끝날 때까지
# 흐리게 남겨 두기 때문에, 이렇게 하지 않으면 답변을 만드는 동안 홈 화면(제목·입력창·추천 칩·옷장)이
# 대화 아래에 겹쳐 보입니다.
if not _HOME_MODE:
    st.empty()
_main = st.container(horizontal_alignment="center").container(width=CONTENT_WIDTH)

if _HOME_MODE:
    with _main:
        st.space("xxlarge")
        st.markdown("# :orange[:material/checkroom:]", text_alignment="center", anchors=False)
        st.markdown("## 오늘 어떤 코디를 찾아드릴까요?", text_alignment="center", anchors=False)
        st.space("small")
        _render_input("home_input", "코디, 사이즈, 세탁법, 교환/환불에 대해 물어보세요...", _on_home_submit)
        with st.container(horizontal_alignment="center"):
            st.pills(
                "추천 질문", list(SUGGESTIONS), key="suggestion",
                label_visibility="collapsed", on_change=_on_suggestion,
            )
        _dialog = st.session_state.pop("show_dialog", None)
        if _dialog == "coordi":
            _coordi_dialog()
        elif _dialog == "care":
            _care_dialog()
else:
    with st.bottom:
        with st.container(horizontal_alignment="center"):
            with st.container(width=CONTENT_WIDTH):
                _render_input("chat_input", "예) 겨울 면접 뭐 입지? / 니트 세탁법 알려줘", _on_chat_submit)

gender_selected, gender_label, gender_code, body = _read_body_state()
selected_style = st.session_state.preferred_style
allow_general = st.session_state.allow_general


# ----------------------------------------------------------------------
# 답변 메시지 그리기
# ----------------------------------------------------------------------
def _render_shopping_items(items: list, gender_label: str, msg_idx: int) -> None:
    """코디 카드가 없는 상황별코디 답변용: 상황에 맞는 아이템 검색 링크 카드(코디 카드와 같은 모양)."""
    render_shop_links(
        [{"label": item, "search": item if item in NO_GENDER_PREFIX_ITEMS else f"{gender_label} {item}"} for item in items],
        key_prefix=f"tpo{msg_idx}",
    )


def _render_error_expander(payload: dict) -> None:
    if payload.get("error"):
        with st.expander("오류 상세 (개발자용)"):
            st.code(_mask_secrets(payload["error"]))


def _render_sources(sources: list) -> None:
    """답변 근거로 검색된 참고 자료(제목 · 출처 링크 · 본문 일부)를 접어서 보여줍니다."""
    sources = [s for s in sources or [] if isinstance(s, dict)]
    if not sources:
        return
    with st.expander(f"참고 자료 {len(sources)}건", icon=":material/menu_book:"):
        for source in sources:
            title = str(source.get("title") or "(제목 없음)")
            link = str(source.get("source") or "")
            with st.container(horizontal=True, vertical_alignment="center", gap="small"):
                if link.startswith(("http://", "https://")):
                    st.markdown(f"[{title}]({link})", width="content")
                else:
                    st.markdown(f"**{title}**", width="content")
                if source.get("category"):
                    st.badge(str(source["category"]), color="gray")
            if link and not link.startswith(("http://", "https://")):
                st.caption(link)
            text = str(source.get("text") or "").strip()
            if text:
                preview = text[:SOURCE_PREVIEW_CHARS] + ("…" if len(text) > SOURCE_PREVIEW_CHARS else "")
                st.caption(preview)


def _render_assistant_extra(payload: dict, gender_code: str, gender_label: str, msg_idx: int) -> Optional[dict]:
    """답변 텍스트 아래의 나머지 영역(사이즈/기온 캡션/코디 카드 또는 쇼핑 링크/참고 자료)을 그립니다.

    "자료에 없습니다"로 시작하는 거절 답변이면 아무것도 그리지 않습니다 (기존과 동일).
    outfit 카드에서 사용자가 스타일변경/다른코디 버튼을 눌렀으면 그 action dict 를
    반환합니다(없으면 None). app.py 쪽에서 이 action 을 보고 후속 질문을 다시 보냅니다.
    """
    answer_text = payload.get("answer") or ""
    if answer_text.startswith("자료에 없습니다"):
        return None

    category_list = _category_list(payload.get("category"))
    weather = payload.get("weather")
    outfit = payload.get("outfit")
    action = None

    if _render_size_info is not None:
        _render_size_info(payload.get("size"))

    # size_missing: 1팀이 아직 반환하지 않으면 None/빈 리스트이므로 자동으로 표시되지 않습니다.
    size_missing = payload.get("size_missing")
    if size_missing:
        missing_labels = [_SIZE_MISSING_LABELS.get(str(item), str(item)) for item in size_missing]
        st.caption(f"입력창 안의 '체형'에서 {', '.join(missing_labels)} 정보를 입력하면 더 정확한 사이즈 추천을 받을 수 있어요.")

    # 날씨 전용 답변(category "날씨")은 답변 문장 안에 기온이 이미 들어있으므로
    # 아래 "오늘 기온 N도" 캡션은 중복 표시되지 않게 숨깁니다.
    if weather and weather.get("temp") is not None and "날씨" not in category_list:
        st.caption(f"오늘 기온 {weather['temp']}도 (출처: {weather.get('source', 'Open-Meteo')})")

    if outfit:
        # 코디 결과 카드(사진+아이템+세탁/구매/정책 expander + 스타일변경/다른코디)
        if _render_outfit_card is not None:
            action = _render_outfit_card(
                outfit, payload.get("policy"), gender_code, gender_label, msg_idx, SHOP_URLS, PALETTE_NAMES,
                sources=payload.get("sources"),
            )
        else:
            st.info(f"코디 결과 카드를 표시할 수 없습니다. ({_mask_secrets(_UI_OUTFIT_IMPORT_ERROR)})")
    elif "상황별코디" in category_list:
        # 코디 카드가 없는 상황별코디 답변은 상황에 맞는 쇼핑몰 검색 링크만 보여줍니다.
        items = shopping_items_for(payload.get("tpo_id"))
        if items:
            _render_shopping_items(items, gender_label, msg_idx)

    _render_sources(payload.get("sources"))
    return action


def _render_general_warning(container) -> None:
    container.warning("자료에 없어 AI 일반 지식으로 답변했습니다. 정확하지 않을 수 있습니다")


def _render_assistant_payload(payload: dict, gender_code: str, gender_label: str, msg_idx: int) -> Optional[dict]:
    """답변 텍스트 + 나머지 영역을 한 번에 그립니다. (대화 기록을 다시 그릴 때,
    그리고 스트리밍을 지원하지 않을 때 사용합니다.) 코디 카드의 후속 action(있으면)을 그대로
    반환합니다.

    답변 영역과 나머지 영역을 각각 컨테이너 하나로 묶습니다. 스트리밍으로 그릴 때도 같은 구조
    (컨테이너 2개)를 써서, 답변이 끝난 뒤 화면을 다시 그릴 때 코디 카드가 잠깐 겹쳐 보이지 않게 합니다.
    """
    with st.container():
        if payload.get("general_knowledge"):
            _render_general_warning(st)
        st.markdown(payload.get("answer") or "")
        _render_error_expander(payload)
    with st.container():
        return _render_assistant_extra(payload, gender_code, gender_label, msg_idx)


def _queue_outfit_followup(message: dict, action: dict) -> None:
    """코디 카드의 스타일 버튼/"다른 코디 보기"를 누르면, 같은 질문을 style/exclude 를 바꿔
    다시 보냅니다. 일반 질문과 똑같이 대기열(pending_prompt)로 보내서 답변이 스트리밍으로 나옵니다."""
    question = message.get("question") or message.get("content") or ""
    # 사이즈 흐름 뒤의 코디처럼 체형 수치 없이 물었던 질문은 다시 물을 때도 체형 수치를 빼고 보냅니다.
    no_body = message.get("no_body")
    if "style" in action:
        queued = _queue_prompt(
            question, display=f"{action['style']} 스타일로 다시 추천해줘", style=action["style"], no_body=no_body,
        )
    elif action.get("exclude_add"):
        queued = _queue_prompt(
            question, display="다른 코디도 보여줘", exclude=list(st.session_state.get("shown_outfits", [])),
            no_body=no_body,
        )
    else:
        queued = False
    if queued:
        st.rerun()


def _stream_answer(prompt: str, call_options: dict, history: list) -> dict:
    """answer_question_stream 으로 답변을 글자 단위로 보여주고, 최종 결과 dict 를 돌려줍니다.

    rag.py 는 첫 글자를 내보내기 전에 질문 분류 → 자료 검색을 끝내므로, 그동안은 진행 상태를
    보여주고 첫 글자가 나오면 걸린 시간으로 바꿉니다.
    """
    warning_slot = st.empty()
    started = time.time()
    with st.status(":shimmer[질문을 분석하고 자료를 찾는 중…]", type="compact") as status:
        st.caption("질문 분류 → 날씨 확인(필요할 때) → 자료 검색 → 답변 작성")
        token_iterator, get_result = _STREAM_FUNC(
            prompt, **_build_call_kwargs(_STREAM_FUNC, lat, lon, history, **call_options)
        )
        tokens = iter(token_iterator)
        first_token = next(tokens, None)
        status.update(label=f"자료를 찾는 데 {time.time() - started:.0f}초 걸렸어요", state="complete")
    stream = itertools.chain([first_token] if first_token is not None else [], tokens)
    with st.spinner("답변을 정리하는 중…"):
        answer_text = st.write_stream(stream)
    result = _normalize_result(get_result(), answer_text if isinstance(answer_text, str) else "")
    if result.get("general_knowledge"):
        _render_general_warning(warning_slot)
    return result


# ----------------------------------------------------------------------
# 홈 화면 / 대화 화면
# ----------------------------------------------------------------------
if _HOME_MODE:
    with _main:
        # --- 내 옷장 (저장한 코디) ---------------------------------------
        st.space("xlarge")
        with st.container(horizontal=True, vertical_alignment="center"):
            st.markdown("##### 내 옷장 (최근 저장)", width="content", anchors=False)
            st.space("stretch")
            if st.button("모두 보기", type="tertiary", key="wardrobe_all"):
                wardrobe_dialog()
        _recent = list(reversed(st.session_state.wardrobe))[:3]
        if _recent:
            for _column, _saved in zip(st.columns(3), _recent):
                with _column:
                    render_saved_compact(_saved)
        else:
            st.caption("코디 추천을 받고 \"옷장에 저장\"을 누르면 여기에 모여요.")
        st.space("large")
        st.divider()
        st.caption(
            "  |  ".join(x for x in (
                "의류 쇼핑몰 코디 추천 · 고객응대 RAG 챗봇",
                f"Streamlit + LangGraph + {str(_VECTOR_DB_LABEL).capitalize()}",
                f"LLM: {_LLM_LABEL}" if _LLM_LABEL else "",
                f"임베딩: {_EMBEDDING_LABEL}" if _EMBEDDING_LABEL else "",
                f"벡터 DB: {str(_VECTOR_DB_LABEL).capitalize()}",
            ) if x),
        )
else:
    # 기존 대화 기록 표시 (항상 한 번에 표시, 스트리밍 없음)
    with _main:
        _last_idx = len(st.session_state.messages) - 1
        for msg_idx, message in enumerate(st.session_state.messages):
            with st.chat_message(message["role"]):
                if message.get("flow"):
                    # 사이즈 추천 채팅 흐름의 질문/답. 마지막 질문에는 빠른 답 버튼을 붙입니다.
                    st.markdown(message["content"])
                    if (msg_idx == _last_idx and message["role"] == "assistant"
                            and st.session_state.get("size_flow") and not _is_busy()):
                        _render_size_flow_controls(msg_idx)
                elif message["role"] == "assistant":
                    action = _render_assistant_payload(message, gender_code, gender_label, msg_idx)
                    if action:
                        _queue_outfit_followup(message, action)
                else:
                    st.markdown(message["content"])

_pending = st.session_state.get("pending_prompt")

if _pending:
    prompt = _pending["text"]
    with _main:
        _msgs = st.session_state.messages
        _already_added = bool(_msgs) and _msgs[-1].get("role") == "user" and _msgs[-1].get("pid") == _pending["id"]
        if _already_added:
            # 이전 실행에서 질문은 이미 추가됐고(위 대화 기록에 표시됨) 답변만 아직 없습니다.
            history = _build_history(_msgs[:-1])
            new_msg_idx = len(_msgs)
        else:
            # 이번 질문을 메시지 목록에 추가하기 "전"에 history 를 뽑아야 현재 질문이 섞이지 않습니다.
            history = _build_history(_msgs)
            # 유저 메시지 다음에 들어갈 이번 답변 메시지의 최종 인덱스 (위젯 key 용)
            new_msg_idx = len(_msgs) + 1
            display_text = _pending.get("display") or prompt
            _msgs.append({"role": "user", "content": display_text, "pid": _pending["id"]})
            with st.chat_message("user"):
                st.markdown(display_text)

        if _pending.get("no_history"):
            history = []
        call_options = dict(
            body=None if _pending.get("no_body") else body,
            style=_pending.get("style") or selected_style, exclude=_pending.get("exclude"),
            allow_general=allow_general, gender=gender_selected,
        )
        with st.chat_message("assistant"):
            if _STREAM_FUNC is not None:
                # answer_question_stream 이 있으면 글자가 이어서 나타나도록 표시합니다.
                # 대화 기록을 다시 그릴 때(_render_assistant_payload)와 같은 구조: 답변 영역 / 나머지 영역
                answer_area, extra_area = st.container(), st.container()
                try:
                    with answer_area:
                        result = _stream_answer(prompt, call_options, history)
                        _render_error_expander(result)
                    _track_outfit(result)
                    with extra_area:
                        _render_assistant_extra(result, gender_code, gender_label, new_msg_idx)
                except Exception as exc:
                    result = _error_result(f"{type(exc).__name__}: {exc}")
                    with answer_area:
                        st.markdown(result["answer"])
                        _render_error_expander(result)
            else:
                # answer_question_stream 이 없으면(mock 모드 등) 기존 방식으로 한 번에 표시합니다.
                with st.spinner("답변을 준비하는 중…"):
                    result = _call_answer_question(prompt, lat, lon, history=history, **call_options)
                _track_outfit(result)
                _render_assistant_payload(result, gender_code, gender_label, new_msg_idx)

        assistant_message = {"role": "assistant", "content": result.get("answer", "")}
        assistant_message.update(result)
        # 후속 질문(스타일 변경/다른 코디)은 화면에 보인 문구가 아니라 원래 질문으로 다시 묻습니다.
        assistant_message["question"] = prompt
        if _pending.get("no_body"):
            assistant_message["no_body"] = True
        st.session_state.messages.append(assistant_message)
        st.session_state.pop("pending_prompt", None)
        # 이어서 보낼 질문(사이즈 답변 뒤의 코디 추천 등)이 있으면 대기열에 넣습니다.
        _then = _pending.get("then")
        if _then and not result.get("error"):
            _queue_prompt(
                _then["text"], display=_then.get("display"),
                no_body=_then.get("no_body"), no_history=_then.get("no_history"),
            )
    # 생성 중에 잠가 둔 체형·설정·카드 버튼을 다시 쓸 수 있게 화면을 한 번 더 그립니다.
    # (답변은 이미 저장돼 있으므로 LLM 을 다시 부르지 않고, 저장된 내용만 다시 그립니다.)
    st.rerun()
