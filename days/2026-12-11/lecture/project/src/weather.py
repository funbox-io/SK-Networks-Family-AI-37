# -*- coding: utf-8 -*-
"""
의류 쇼핑몰 CS 챗봇 RAG 프로젝트 - 날씨 조회 모듈

Open-Meteo API(키 필요 없음)로 현재 기온/날씨 코드를 가져와서,
rag.py의 "상황별코디" 추천에 참고할 수 있는 형태로 가공합니다.

※ 날씨 API가 실패하거나 느려도 챗봇 전체가 멈추면 안 되므로,
   어떤 예외가 나든 예외를 던지지 않고 None을 반환합니다.
"""

import requests

import config

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

# WMO(세계기상기구) weather_code -> 한국어 설명
# https://open-meteo.com/en/docs 의 WMO Weather interpretation codes 표를 참고해 간단히 구성
WMO_CODE_DESC = {
    0: "맑음",
    1: "대체로 맑음",
    2: "구름 조금",
    3: "흐림",
    45: "안개",
    48: "짙은 안개",
    51: "약한 이슬비",
    53: "이슬비",
    55: "강한 이슬비",
    56: "약한 착빙성 이슬비",
    57: "강한 착빙성 이슬비",
    61: "약한 비",
    63: "비",
    65: "강한 비",
    66: "약한 착빙성 비",
    67: "강한 착빙성 비",
    71: "약한 눈",
    73: "눈",
    75: "강한 눈",
    77: "싸락눈",
    80: "약한 소나기",
    81: "소나기",
    82: "강한 소나기",
    85: "약한 눈 소나기",
    86: "강한 눈 소나기",
    95: "뇌우",
    96: "약한 우박을 동반한 뇌우",
    99: "강한 우박을 동반한 뇌우",
}


def _describe_code(code) -> str:
    return WMO_CODE_DESC.get(code, "알 수 없음")


def get_weather(lat: float = 37.57, lon: float = 126.98) -> dict | None:
    """
    위도/경도 기준 현재 날씨를 조회합니다.
    성공 시: {"temp": 숫자, "code": 숫자, "label": "따뜻한 날씨"|"추운 날씨", "desc": "흐림", "source": "Open-Meteo"}
    실패/타임아웃 시: None (예외를 던지지 않음)
    """
    try:
        response = requests.get(
            OPEN_METEO_URL,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,weather_code",
                "timezone": "Asia/Seoul",
            },
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()

        current = data["current"]
        temp = current["temperature_2m"]
        code = current["weather_code"]

        label = "따뜻한 날씨" if temp >= config.WARM_TEMP_THRESHOLD_C else "추운 날씨"

        return {
            "temp": temp,
            "code": code,
            "label": label,
            "desc": _describe_code(code),
            "source": "Open-Meteo",
        }
    except Exception:
        # 네트워크 오류, 타임아웃, 응답 형식 오류 등 어떤 문제든
        # 날씨 없이 기존 흐름을 이어갈 수 있도록 None만 반환합니다.
        return None


if __name__ == "__main__":
    # 간단한 수동 확인용: 서울/부산/제주 좌표로 조회해봅니다.
    for name, lat, lon in [
        ("서울", 37.57, 126.98),
        ("부산", 35.18, 129.08),
        ("제주", 33.50, 126.53),
    ]:
        print(name, get_weather(lat, lon))
