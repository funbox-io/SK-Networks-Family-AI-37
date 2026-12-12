# -*- coding: utf-8 -*-
"""
오늘의 코디 - 쇼핑몰 검색 링크 / TPO -> 아이템별 검색어 매핑 (2팀)

app.py(코디 카드가 없을 때의 "구매하러 가기")와 mock_answers.py 가 같이 씁니다.
"""

import urllib.parse
from typing import Optional

SHOP_URLS = {
    "무신사": "https://www.musinsa.com/search/goods?keyword={q}",
    "하이버": "https://www.hiver.co.kr/search?q={q}",
    "에이블리": "https://mobile.a-bly.com/search/search-result?query={q}&search_type=DIRECT",
}

SHOP_KEYWORDS = {
    "interview": ["정장 재킷", "셔츠", "슬랙스", "구두"],
    "office": ["셔츠", "슬랙스", "가디건", "로퍼"],
    "wedding": ["하객룩 원피스", "블라우스", "정장 재킷", "구두"],
    "date": ["니트", "청바지", "스니커즈"],
    "travel": ["가디건", "청바지", "운동화", "백팩"],
}

# 성별 접두어를 붙이지 않는 검색어(이미 성별이 명확한 아이템)
NO_GENDER_PREFIX_ITEMS = {"하객룩 원피스"}


def shopping_items_for(tpo_id: Optional[str]) -> Optional[list]:
    """tpo_id(예: "interview-cold")에 맞는 검색어 목록. 없으면 None."""
    if not tpo_id:
        return None
    if tpo_id in SHOP_KEYWORDS:
        return SHOP_KEYWORDS[tpo_id]
    return SHOP_KEYWORDS.get(tpo_id.split("-")[0])


# rag.py 는 part 를 한글("상의" 등)로 주고, mock 데이터는 영어("top" 등)로 줍니다. 둘 다 한글로 표시합니다.
_PART_LABELS = {
    "top": "상의", "bottom": "하의", "outer": "아우터", "shoes": "신발",
    "bag": "가방", "dress": "원피스", "acc": "액세서리",
}


def part_label(part) -> str:
    part = str(part or "").strip()
    return _PART_LABELS.get(part.lower(), part)


def search_url(template: str, search_term: str) -> str:
    return template.format(q=urllib.parse.quote(search_term))


def render_shop_links(entries: list, key_prefix: str) -> None:
    """"추천 아이템 쇼핑 링크"를 접이식(expander)으로 그립니다.

    entries: [{"part": "상의"(없어도 됨), "label": "화이트 긴팔 셔츠", "search": "남성 화이트 셔츠"}, ...]
    key_prefix: 메시지마다 다른 값(링크 버튼 key 중복 방지).
    마지막으로 누른 쇼핑몰 버튼만 app.py 의 CSS(.st-key-shop_... a:focus)로 포인트 색이 됩니다.
    (브라우저 포커스만 쓰므로 버튼을 눌러도 화면이 다시 실행되지 않습니다.)
    """
    import streamlit as st  # 화면용 함수에서만 필요 (mock_answers 는 이 모듈의 데이터만 씀)

    entries = [entry for entry in entries if entry.get("search")]
    if not entries:
        return
    # "세탁·관리"처럼 접어 두고, 펼치면 아이템별 쇼핑몰 검색 버튼이 나옵니다.
    with st.expander("추천 아이템 쇼핑 링크"):
        st.caption(f"아이템 {len(entries)}개 · 쇼핑몰 검색 바로가기")
        for row, entry in enumerate(entries):
            with st.container(border=True, horizontal=True, vertical_alignment="center", gap="small"):
                with st.container(gap="xxsmall", width="stretch"):
                    if entry.get("part"):
                        st.badge(part_label(entry["part"]), color="orange")
                    st.markdown(f"**{entry.get('label') or entry['search']}**")
                for col, (shop, template) in enumerate(SHOP_URLS.items()):
                    st.link_button(
                        shop, search_url(template, entry["search"]),
                        icon=":material/arrow_outward:", icon_position="right",
                        key=f"shop_{key_prefix}_{row}_{col}",
                    )
