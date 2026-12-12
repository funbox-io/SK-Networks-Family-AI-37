# -*- coding: utf-8 -*-
"""
오늘의 코디 - 가짜(mock) 답변 (2팀)

src/rag.py 를 import 할 수 없을 때(패키지 누락, .env 키 누락 등) app.py 가 이 모듈의
mock_answer_question() 으로 자동 전환해서, 화면을 항상 확인할 수 있게 합니다.
반환 형식은 rag.answer_question() 과 같습니다.
"""

import json
import urllib.request
from typing import Optional

from shop_links import SHOP_KEYWORDS


# ----------------------------------------------------------------------
# mock 용 날씨 조회 (Open-Meteo, API 키 불필요). 실패해도 예외를 던지지 않습니다.
# ----------------------------------------------------------------------
def _mock_fetch_weather(lat: float, lon: float) -> Optional[dict]:
    try:
        url = (
            "https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}&current=temperature_2m&timezone=Asia%2FSeoul"
        )
        with urllib.request.urlopen(url, timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        temp = data["current"]["temperature_2m"]
        return {"temp": temp, "desc": "", "source": "Open-Meteo"}
    except Exception:
        return None


_MOCK_ANSWERS = {
    "교환·환불": "온라인 주문은 상품 수령 후 7일 이내에 마이페이지 > 주문내역에서 교환/환불 신청을 하실 수 있습니다. (mock 답변)",
    "세탁·보관": "울/니트 소재는 찬물 손세탁 또는 울코스로 세탁하고, 평평하게 펴서 건조하는 것을 권장합니다. (mock 답변)",
    "사이즈가이드": "선택하신 브랜드의 사이즈표를 기준으로, 평소 입는 사이즈보다 한 치수 크게 선택하는 것을 추천드립니다. (mock 답변)",
    "체형별코디": "어깨가 넓은 체형에는 브이넥이나 세로 라인이 강조된 상의가 전체적인 비율을 잡아주는 데 도움이 됩니다. (mock 답변)",
}

# "코디 결과 카드"(이미지+아이템+세탁/구매/정책) mock 데모용 outfit 데이터.
_MOCK_OUTFIT_ITEMS = {
    "interview": [
        {"part": "outer", "name": "코트", "color": "차콜", "reason": "단정하고 중후한 인상을 줍니다.",
         "care": ["드라이클리닝을 권장합니다."], "shop_keyword": "차콜 코트"},
        {"part": "top", "name": "셔츠", "color": "화이트", "reason": "깔끔한 이미지를 더해줍니다.",
         "care": [], "shop_keyword": "화이트 셔츠"},
        {"part": "bottom", "name": "슬랙스", "color": "차콜", "reason": "코트와 통일감 있게 포멀한 분위기를 만듭니다.",
         "care": [], "shop_keyword": "차콜 슬랙스"},
        {"part": "shoes", "name": "구두", "color": "블랙", "reason": "면접 복장의 격식을 완성합니다.",
         "care": ["가죽 전용 크림으로 관리해 주세요."], "shop_keyword": "블랙 구두"},
    ],
    "office": [
        {"part": "top", "name": "셔츠", "color": "화이트", "reason": "사무실에서 단정하게 보입니다.",
         "care": [], "shop_keyword": "화이트 셔츠"},
        {"part": "outer", "name": "가디건", "color": "베이지", "reason": "포근하면서도 깔끔한 느낌을 줍니다.",
         "care": ["손세탁 또는 울코스를 권장합니다."], "shop_keyword": "베이지 가디건"},
        {"part": "bottom", "name": "슬랙스", "color": "네이비", "reason": "상의와 차분하게 어울립니다.",
         "care": [], "shop_keyword": "네이비 슬랙스"},
        {"part": "shoes", "name": "로퍼", "color": "브라운", "reason": "캐주얼하면서도 단정한 마무리를 해줍니다.",
         "care": [], "shop_keyword": "브라운 로퍼"},
    ],
    "wedding": [
        {"part": "dress", "name": "하객룩 원피스", "color": "아이보리", "reason": "하객룩으로 단정하고 화사한 느낌을 줍니다.",
         "care": ["드라이클리닝을 권장합니다."], "shop_keyword": "아이보리 원피스"},
        {"part": "outer", "name": "재킷", "color": "베이지", "reason": "격식 있는 자리에 어울리는 포인트가 됩니다.",
         "care": [], "shop_keyword": "베이지 재킷"},
        {"part": "shoes", "name": "구두", "color": "블랙", "reason": "하객룩을 깔끔하게 마무리합니다.",
         "care": [], "shop_keyword": "블랙 구두"},
    ],
    "date": [
        {"part": "top", "name": "니트", "color": "아이보리", "reason": "부드럽고 다정한 분위기를 줍니다.",
         "care": ["찬물 손세탁을 권장합니다."], "shop_keyword": "아이보리 니트"},
        {"part": "bottom", "name": "청바지", "color": "블루", "reason": "캐주얼하면서 편안한 느낌을 더합니다.",
         "care": [], "shop_keyword": "블루 청바지"},
        {"part": "shoes", "name": "스니커즈", "color": "화이트", "reason": "전체적으로 산뜻한 느낌을 완성합니다.",
         "care": [], "shop_keyword": "화이트 스니커즈"},
    ],
    "travel": [
        {"part": "outer", "name": "가디건", "color": "카키", "reason": "활동하기 편하면서 보온성도 챙겨줍니다.",
         "care": [], "shop_keyword": "카키 가디건"},
        {"part": "bottom", "name": "청바지", "color": "블루", "reason": "이동이 많은 여행에 편안합니다.",
         "care": [], "shop_keyword": "블루 청바지"},
        {"part": "shoes", "name": "운동화", "color": "화이트", "reason": "장시간 걷기에 편한 선택입니다.",
         "care": [], "shop_keyword": "화이트 운동화"},
    ],
    "default": [
        {"part": "top", "name": "니트", "color": "네이비", "reason": "체형을 보완하면서 무난하게 어울립니다.",
         "care": ["찬물 손세탁을 권장합니다."], "shop_keyword": "네이비 니트"},
        {"part": "bottom", "name": "청바지", "color": "블루", "reason": "활동성과 스타일을 함께 살려줍니다.",
         "care": [], "shop_keyword": "블루 청바지"},
        {"part": "shoes", "name": "스니커즈", "color": "화이트", "reason": "캐주얼한 코디를 깔끔하게 완성합니다.",
         "care": [], "shop_keyword": "화이트 스니커즈"},
    ],
}

_MOCK_OUTFIT_STYLE_BY_BASE = {
    "interview": "포멀", "office": "포멀", "wedding": "포멀", "date": "캐주얼", "travel": "캐주얼",
}


def mock_outfit(tpo_id: Optional[str], category_list: list) -> Optional[dict]:
    """mock 모드에서 코디 카드에 보여줄 가짜 outfit. 매칭되는 것이 없으면 None."""
    base = (tpo_id or "").split("-")[0] if tpo_id else None
    items = _MOCK_OUTFIT_ITEMS.get(base) if base else None
    if not items and "체형별코디" in category_list:
        base = "default"
        items = _MOCK_OUTFIT_ITEMS.get(base)
    if not items:
        return None
    style = _MOCK_OUTFIT_STYLE_BY_BASE.get(base, "캐주얼")
    return {
        "style": style,
        "reason": f"{style} 스타일로 상황에 맞는 코디를 추천드립니다. (mock)",
        "items": [dict(item) for item in items],
    }


_MOCK_KEYWORDS = {
    "교환·환불": ["환불", "교환", "반품"],
    "세탁·보관": ["세탁", "보관", "드라이클리닝"],
    "사이즈가이드": ["사이즈", "치수"],
    "체형별코디": ["체형", "어깨", "다리", "키가"],
    "상황별코디": ["결혼식", "하객", "면접", "출근", "등산", "데이트", "여행"],
}

# 상황별코디 질문에서 어떤 상황(TPO)인지 추정하기 위한 키워드 -> tpo_id 베이스값
_MOCK_SITUATION_TPO = [
    ("면접", "interview"),
    ("출근", "office"),
    ("결혼식", "wedding"),
    ("하객", "wedding"),
    ("데이트", "date"),
    ("여행", "travel"),
]
_MOCK_COLD_KEYWORDS = ["겨울", "추운", "추워", "눈"]
_MOCK_HOT_KEYWORDS = ["여름", "더운", "더워", "무더위"]


def _mock_classify(question: str) -> str:
    for category, keywords in _MOCK_KEYWORDS.items():
        if any(keyword in question for keyword in keywords):
            return category
    return "기타"


def _mock_tpo_id(question: str) -> Optional[str]:
    base = None
    for keyword, tpo in _MOCK_SITUATION_TPO:
        if keyword in question:
            base = tpo
            break
    if base is None:
        return None
    if any(keyword in question for keyword in _MOCK_COLD_KEYWORDS):
        return f"{base}-cold"
    if any(keyword in question for keyword in _MOCK_HOT_KEYWORDS):
        return f"{base}-hot"
    return base


def mock_answer_question(question: str, lat: float = 37.57, lon: float = 126.98) -> dict:
    """rag.py 를 아직 쓸 수 없을 때(import 실패 시) 화면을 확인할 수 있는 가짜 응답."""
    category = _mock_classify(question)

    if category == "기타":
        return {
            "answer": "자료에 없습니다. 고객센터에 문의해 주세요. (mock 답변)",
            "sources": [],
            "category": "기타",
            "tpo_id": None,
            "weather": None,
        }

    if category == "상황별코디":
        tpo_id = _mock_tpo_id(question)
        items = SHOP_KEYWORDS.get(tpo_id) or SHOP_KEYWORDS.get((tpo_id or "").split("-")[0]) or []
        keyword_text = ", ".join(items) if items else "상황에 맞는"
        answer = f"{keyword_text} 스타일을 추천드립니다. (mock 답변)"
    else:
        tpo_id = None
        answer = _MOCK_ANSWERS[category]

    return {
        "answer": answer,
        "sources": [
            {
                "title": f"{category} 안내 (mock)",
                "source": "https://example.com/cs/guide",
                "category": category,
                "text": "",
            },
            {
                "title": f"{category} FAQ (mock)",
                "source": "https://example.com/cs/faq",
                "category": category,
            },
        ],
        "category": category,
        "tpo_id": tpo_id,
        "weather": _mock_fetch_weather(lat, lon),
    }
