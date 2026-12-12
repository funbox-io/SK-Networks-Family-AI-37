# -*- coding: utf-8 -*-
"""
오늘의 코디 - 홈 화면 "내 옷장" 카드 / "모두 보기" 대화상자 (2팀)

옷장 목록은 st.session_state.wardrobe 에 있고, 바뀔 때마다 wardrobe_store 로 파일에 저장합니다.
"""

import os
from typing import Optional

import streamlit as st

from wardrobe_store import save_wardrobe


def _format_saved_date(iso_date: Optional[str]) -> str:
    try:
        _, month, day = (iso_date or "").split("-")
        return f"{int(month)}월 {int(day)}일"
    except ValueError:
        return iso_date or ""


def _saved_title(saved: dict) -> str:
    names = [str(item.get("name")) for item in saved.get("items") or [] if item.get("name")]
    title = " & ".join(names[:2]) or "저장한 코디"
    return f"{saved['style']} · {title}" if saved.get("style") else title


def render_saved_card(saved: dict, deletable: bool = False) -> None:
    with st.container(border=True, gap="xsmall"):
        if saved.get("image_path") and os.path.isfile(saved["image_path"]):
            st.image(saved["image_path"], width="stretch")
        else:
            with st.container(height=120, horizontal_alignment="center", vertical_alignment="center"):
                st.markdown(":material/checkroom:", width="content")
        st.markdown(f"**{_saved_title(saved)}**")
        st.caption(_format_saved_date(saved.get("date")))
        if deletable and st.button("삭제", key=f"delete_{saved['id']}", icon=":material/delete:", type="tertiary"):
            st.session_state.wardrobe.remove(saved)
            save_wardrobe(st.session_state.wardrobe)
            # 대화상자는 열어 둔 채 목록만 새로 그립니다. 닫으면(on_dismiss) 홈 화면도 다시 그려집니다.
            st.rerun(scope="fragment")


def render_saved_compact(saved: dict) -> None:
    """홈 화면용 작은 카드: 왼쪽 썸네일 + 오른쪽 제목·날짜."""
    with st.container(border=True, horizontal=True, vertical_alignment="center", gap="small"):
        if saved.get("image_path") and os.path.isfile(saved["image_path"]):
            st.image(saved["image_path"], width=64)
        else:
            st.markdown("### :orange[:material/checkroom:]", width="content", anchors=False)
        with st.container(gap=None, width="stretch"):
            st.markdown(f"**{_saved_title(saved)}**")
            st.caption(_format_saved_date(saved.get("date")))


@st.dialog("내 옷장", width="large", on_dismiss="rerun")
def wardrobe_dialog() -> None:
    wardrobe = list(reversed(st.session_state.wardrobe))
    if not wardrobe:
        st.caption("아직 저장한 코디가 없습니다.")
        return
    for row_start in range(0, len(wardrobe), 3):
        for column, saved in zip(st.columns(3), wardrobe[row_start:row_start + 3]):
            with column:
                render_saved_card(saved, deletable=True)
