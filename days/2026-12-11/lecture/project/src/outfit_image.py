# -*- coding: utf-8 -*-
"""
오늘의 코디 - 코디 전체 착장 이미지 생성 모듈 (2팀 담당)

generate_outfit_image(items, gender) -> 이미지 파일 경로(str) 또는 None

- OpenAI Image API 를 사용합니다. 키는 .env 의 OPENAI_API_KEY 만 사용하고,
  키 값이나 원본 예외 메시지는 어디에도 출력/로그하지 않습니다 (예외 타입/모델명만 로그).
- gpt-image-1(size 1024x1024, quality low)을 먼저 시도하고, 실패하면(권한 오류 포함)
  dall-e-3 로 자동 전환합니다.
- (gender + items의 name/color 를 정렬해 만든) 해시를 파일명으로 써서
  data/images/generated/{hash}.png 에 캐시합니다. 캐시가 있으면 API를 호출하지 않습니다.
- 타임아웃(30초)/키 오류/요청 거부 등 어떤 실패에도 예외를 던지지 않고 None을 반환합니다.
"""

from __future__ import annotations

import base64
import hashlib
import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(PROJECT_ROOT, "data", "images", "generated")

REQUEST_TIMEOUT_SECONDS = 30.0
PROMPT_VERSION = "style-v4"
STYLE_DIRECTIONS = {
    "캐주얼": "Relaxed everyday fashion, natural comfortable proportions and an effortless casual editorial mood.",
    "미니멀": "Minimal fashion editorial: clean lines, restrained construction, simple details and an uncluttered silhouette.",
    "포멀": "Formal fashion editorial: precise structured tailoring, polished proportions and refined suit-like presentation, only where compatible with the listed garments.",
    "스트릿": "Street fashion editorial: bold proportions and oversized or wide silhouettes where compatible with the listed garments; use cargo details or graphics only when explicitly specified in the item list.",
}

# 시도 순서: (model, quality). gpt-image-1 이 실패하면(권한 오류/모델 폐기 등) 다음 모델로 넘어갑니다.
# gpt-image-2 는 gpt-image-1 이 계정에서 막혀 있거나 더 이상 제공되지 않을 때를 대비한 2차 시도이고,
# dall-e-3 는 마지막 안전망입니다. (계정에 따라 어떤 모델이 열려 있는지 다르므로 순서대로 시도합니다.)
_MODEL_ATTEMPTS = [
    ("gpt-image-1", "medium"),
    ("gpt-image-2", "medium"),
    ("dall-e-3", "standard"),
]

GENDER_EN = {"남성": "man", "여성": "woman", "m": "man", "f": "woman"}

# 한국어 색/아이템 이름 -> 영어. 사전에 없는 값은 원문 그대로 프롬프트에 넣습니다.
_COLOR_EN = {
    "차콜": "charcoal", "네이비": "navy", "블랙": "black", "화이트": "white",
    "그레이": "gray", "라이트그레이": "light gray", "베이지": "beige", "브라운": "brown",
    "카키": "khaki", "아이보리": "ivory", "레드": "red", "블루": "blue", "라이트블루": "light blue",
    "그린": "green", "올리브": "olive", "옐로우": "yellow", "핑크": "pink", "퍼플": "purple",
    "데님": "denim", "데님블루": "denim blue", "카멜": "camel", "와인": "burgundy", "민트": "mint",
}

_ITEM_EN = {
    "코트": "coat", "재킷": "jacket", "블레이저": "blazer", "셔츠": "dress shirt",
    "니트": "knit sweater", "슬랙스": "trousers", "청바지": "jeans", "구두": "oxford shoes",
    "운동화": "sneakers", "원피스": "dress", "하객룩 원피스": "guest dress", "스커트": "skirt",
    "가디건": "cardigan", "로퍼": "loafers", "티셔츠": "t-shirt", "스니커즈": "sneakers",
    "블라우스": "blouse", "백팩": "backpack", "넥타이": "necktie", "면바지": "cotton chinos (not denim jeans)",
    "면 바지": "cotton chinos (not denim jeans)",
}


def _translate(table: dict, value: Optional[str]) -> str:
    if not value:
        return ""
    value = str(value).strip()
    return table.get(value, value)


def _build_prompt(items: list, gender: str, style: Optional[str] = None) -> str:
    gender_en = GENDER_EN.get(gender, "person")
    phrases = []
    for item in items:
        color_en = _translate(_COLOR_EN, item.get("color"))
        name_en = _translate(_ITEM_EN, item.get("name"))
        part = str(item.get("part") or "").strip()
        detail = str(item.get("reason") or "").strip()
        phrase = f"{color_en} {name_en}".strip()
        if part:
            phrase += f" (category: {part})"
        if detail:
            phrase += f" (recommendation detail: {detail})"
        if phrase:
            phrases.append(phrase)
    items_text = ", ".join(phrases) if phrases else "a complete outfit"

    direction = STYLE_DIRECTIONS.get(style, "")
    return (
        f"High-quality fashion shopping editorial, realistic product photography of an outfit for a {gender_en}. "
        "True top-down flat lay on a clean plain light neutral background, soft natural studio light. "
        "Arrange the listed pieces separately with generous spacing and minimal overlap; fully show each "
        "garment's silhouette, cut, construction and material, including any top, bottom, outerwear and shoes. "
        "Precisely render this exhaustive item list: "
        f"{items_text}. Style direction: {direction or 'present the listed outfit faithfully'}. "
        "Show exactly the listed items and their specified colors, one of each, with no added garments, "
        "accessories, graphics or patterns unless explicitly listed. Never change an item's color, type, "
        "material, or explicitly specified fit. Use recommendation details only when they describe the item itself. "
        "Do not turn cotton chinos into denim jeans. "
        "Style cues are subordinate to the item list. "
        "Realistic fabric texture, no person, no mannequin, no text, no logo, "
        "no brand label, watermark or lettering, square composition."
    )


def _cache_key(items: list, gender: str, style: Optional[str] = None) -> str:
    normalized = sorted(
        f"{(item.get('name') or '').strip()}:{(item.get('color') or '').strip()}" for item in items
    )
    raw = f"{gender}|" + "|".join(normalized)
    if style:
        details = sorted(f"{item.get('part') or ''}:{item.get('name') or ''}:{item.get('color') or ''}:{item.get('reason') or ''}" for item in items)
        raw = f"{PROMPT_VERSION}|{style}|{raw}|" + "|".join(details)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def _cache_path(cache_key: str) -> str:
    return os.path.join(CACHE_DIR, f"{cache_key}.png")


def _request_image_bytes(prompt: str) -> tuple[bytes, str]:
    """OpenAI Image API 를 호출해 (이미지 바이트, 사용한 모델명) 을 반환합니다.
    모든 시도가 실패하면 마지막 예외를 그대로 던집니다 (상위에서 잡아서 None 처리)."""
    from dotenv import load_dotenv

    # load_dotenv()를 인자 없이 호출하면 호출 스택(프레임)을 보고 .env 위치를 추정하는데,
    # Streamlit이 app.py를 exec()로 실행하거나 호출 경로가 깊어지면 이 추정이 실패해
    # 프로젝트 루트의 .env를 못 찾는 경우가 있다. 이 모듈의 실제 위치(PROJECT_ROOT)를
    # 기준으로 명시적인 경로를 넘겨서 그 문제를 피한다.
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY가 설정되지 않았습니다.")

    import openai

    client = openai.OpenAI(api_key=api_key, timeout=REQUEST_TIMEOUT_SECONDS)

    last_error: Optional[Exception] = None
    for model, quality in _MODEL_ATTEMPTS:
        try:
            # response_format 파라미터는 모델/계정에 따라 "Unknown parameter" 로 거부될 수 있어
            # 보내지 않고, 응답에 b64_json 또는 url 중 있는 것을 그대로 받습니다.
            response = client.images.generate(
                model=model,
                prompt=prompt,
                size="1024x1024",
                quality=quality,
                n=1,
            )
            image_data = response.data[0]
            b64 = getattr(image_data, "b64_json", None)
            if b64:
                return base64.b64decode(b64), model

            url = getattr(image_data, "url", None)
            if url:
                import urllib.request

                with urllib.request.urlopen(url, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
                    return resp.read(), model

            raise RuntimeError("이미지 응답에 b64_json/url 이 모두 없습니다.")
        except Exception as exc:  # 권한 오류/모델 폐기 등 -> 다음 모델로 재시도
            last_error = exc
            logger.info("이미지 생성 시도 실패 (model=%s, %s) -> 다음 모델 시도", model, type(exc).__name__)
            continue

    raise last_error if last_error else RuntimeError("이미지 생성에 실패했습니다.")


def generate_outfit_image(items: list, gender: str, allow_generate: bool = True, style: Optional[str] = None) -> Optional[str]:
    """코디 전체 착장 이미지를 생성(또는 캐시에서 재사용)해서 파일 경로를 반환합니다.

    items: outfit["items"] 형식의 리스트 ({"name":..., "color":...} 포함).
    gender: 사이드바의 성별 라벨("남성"/"여성").
    실패 시(키 없음/타임아웃/거부 등) 예외를 던지지 않고 None을 반환합니다.
    """
    if not items:
        return None

    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
    except Exception as exc:
        logger.warning("캐시 폴더 생성 실패: %s", type(exc).__name__)
        return None

    cache_key = _cache_key(items, gender, style)
    cache_path = _cache_path(cache_key)
    if os.path.isfile(cache_path):
        logger.info("코디 이미지 캐시 재사용 (key=%s)", cache_key)
        return cache_path

    if not allow_generate:
        return None

    prompt = _build_prompt(items, gender, style)

    try:
        image_bytes, model_used = _request_image_bytes(prompt)
    except Exception as exc:
        logger.warning("코디 이미지 생성 실패: %s", type(exc).__name__)
        return None

    try:
        with open(cache_path, "wb") as f:
            f.write(image_bytes)
    except Exception as exc:
        logger.warning("코디 이미지 저장 실패: %s", type(exc).__name__)
        return None

    logger.info("코디 이미지 생성 완료 (model=%s, key=%s)", model_used, cache_key)
    return cache_path
