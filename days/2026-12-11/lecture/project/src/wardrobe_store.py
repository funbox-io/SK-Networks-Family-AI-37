# -*- coding: utf-8 -*-
"""
오늘의 코디 - 내 옷장 저장소 (2팀)

저장한 코디를 user_data/wardrobe.json 에 보관해서, 새로고침하거나 앱을 다시 켜도
옷장이 남아 있게 합니다. 읽기/쓰기에 실패해도 예외를 던지지 않습니다(앱은 계속 동작).
"""

import json
import logging
import os

import config

logger = logging.getLogger(__name__)

WARDROBE_PATH = os.path.join(config.BASE_DIR, "user_data", "wardrobe.json")


def load_wardrobe() -> list:
    """저장된 코디 목록. 파일이 없거나 형식이 깨졌으면 빈 리스트."""
    try:
        with open(WARDROBE_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except Exception as exc:
        logger.warning("옷장 파일을 읽지 못했습니다: %s", type(exc).__name__)
        return []
    if not isinstance(data, list):
        return []
    return [entry for entry in data if isinstance(entry, dict) and entry.get("id")]


def save_wardrobe(wardrobe: list) -> bool:
    """코디 목록 전체를 저장합니다. 임시 파일에 쓴 뒤 바꿔치기해서 파일이 반쯤 깨지는 일을 막습니다."""
    try:
        os.makedirs(os.path.dirname(WARDROBE_PATH), exist_ok=True)
        tmp_path = WARDROBE_PATH + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(list(wardrobe), f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, WARDROBE_PATH)
        return True
    except Exception as exc:
        logger.warning("옷장 파일을 저장하지 못했습니다: %s", type(exc).__name__)
        return False
