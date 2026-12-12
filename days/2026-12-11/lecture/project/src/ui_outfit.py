# -*- coding: utf-8 -*-
"""
오늘의 코디 - 코디 결과 카드 화면 조각 (2팀 담당)

app.py 에서 상황별코디/체형별코디 응답(outfit 있음)일 때 호출합니다.
이 파일은 "그리기"만 담당하고, 실제로 answer_question 을 다시 호출하는 것은 app.py 가
render_outfit_card() 의 반환값(action)을 보고 처리합니다. (session_state/히스토리 관리는 app.py 책임)
"""

from __future__ import annotations

import html
import os
import re
from typing import Optional

import streamlit as st
from colors import COLOR_PALETTE

from outfit_image import generate_outfit_image
from shop_links import part_label, render_shop_links
from wardrobe_store import save_wardrobe

STYLE_OPTIONS = ["캐주얼", "미니멀", "포멀", "스트릿"]

_URL_PATTERN = re.compile(r"https?://\S+")
_URL_TRAILING_PUNCT = ".,;:)]}'\">"


def _extract_url(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    match = _URL_PATTERN.search(str(raw))
    if not match:
        return None
    url = match.group(0)
    while url and url[-1] in _URL_TRAILING_PUNCT:
        url = url[:-1]
    return url or None


def _item_label(item: dict) -> str:
    color = str(item.get("color") or "").strip()
    name = str(item.get("name") or "").strip()
    # AI가 이름에 색을 이미 넣어 주는 경우("네이비 정장 재킷")에는 색을 또 붙이지 않습니다.
    label = name if color and name.startswith(color) else f"{color} {name}".strip()
    return label or "아이템"


def _render_care_expander(items: list) -> None:
    care_entries = [(item, item.get("care")) for item in items if item.get("care")]
    if not care_entries:
        return
    with st.expander("세탁·관리"):
        for item, care in care_entries:
            st.markdown(f"**{_item_label(item)}**")
            for tip in care:
                st.markdown(f"- {tip}")


def _short_title(title: str) -> str:
    """"면접 코디 가이드 (봄/여름, 실내)" -> "면접 코디 가이드" 처럼 괄호·부제 앞부분만 남깁니다."""
    return re.split(r"[(\[｜|:·]", str(title or ""), maxsplit=1)[0].strip()


# "유지하라는 가이드" 처럼 가이드 앞 단어가 조사·어미로 끝나면 가이드 이름이 아니라 문장의 일부입니다.
_NOT_NAME_ENDINGS = ("는", "은", "을", "를", "에", "의", "한", "된", "고", "서", "며", "로", "와", "과", "이", "가", "인")
_GUIDE_PATTERN = re.compile(r"((?:[0-9A-Za-z가-힣]+\s+){0,3})([0-9A-Za-z가-힣]*가이드)")


def _mentioned_guide(reason: str) -> Optional[str]:
    """추천 이유 문장에 나온 가이드 이름("면접 복장 가이드" 등)을 찾습니다. 없으면 None."""
    for match in _GUIDE_PATTERN.finditer(reason or ""):
        words = match.group(1).split()
        name_words = []
        for word in reversed(words):  # 가이드 바로 앞 단어부터, 조사·어미로 끝나는 단어가 나오면 멈춤
            if word.endswith(_NOT_NAME_ENDINGS):
                break
            name_words.insert(0, word)
        name = " ".join(name_words + [match.group(2)]).strip()
        if name_words or match.group(2) != "가이드":  # "가이드" 한 단어만이면 이름으로 보지 않음
            return name
    return None


def _matching_source(reason: str, sources: list) -> Optional[dict]:
    """추천 이유의 근거 칩 정보 {"label", "url"} 를 돌려줍니다. 근거를 못 찾으면 None.

    1) 참고 자료 제목(앞부분)이 문장에 그대로 있으면 그 자료.
    2) 문장에 나온 가이드 이름의 단어가 모두 들어 있는 자료 제목이 있으면 그 자료(웹 주소면 링크).
    3) 맞는 자료가 없으면 문장에 나온 가이드 이름만 표시(링크 없음).
    rag 결과에는 아이템별 근거 문서 정보가 없어서, 틀린 출처로 연결하지 않도록 확실할 때만 링크합니다.
    """
    sources = [source for source in sources or [] if isinstance(source, dict)]
    compact_reason = re.sub(r"\s+", "", reason or "")
    for source in sources:
        short = _short_title(source.get("title"))
        if len(short) >= 4 and re.sub(r"\s+", "", short) in compact_reason:
            return {"label": short, "url": str(source.get("source") or ""), "title": str(source.get("title") or "")}
    guide = _mentioned_guide(reason)
    if not guide:
        return None
    words = guide.split()
    for source in sources:
        title = str(source.get("title") or "")
        if all(word in title for word in words):
            return {"label": guide, "url": str(source.get("source") or ""), "title": str(source.get("title") or "")}
    return {"label": guide, "url": "", "title": ""}


def _render_reason_card(items: list, sources: list, msg_idx: int) -> None:
    """"아이템별 추천 이유" 카드: 왼쪽 부위 배지·아이템 이름·근거 칩 / 오른쪽 추천 이유."""
    rows = [item for item in items if item.get("reason")]
    if not rows:
        return
    with st.container(border=True, gap="small"):
        with st.container(gap=None):
            st.markdown("#### :orange[:material/lightbulb:] 아이템별 추천 이유", anchors=False)
            st.caption("참고 자료를 바탕으로 고른 이유")
        for row, item in enumerate(rows):
            with st.container(border=True):
                left, right = st.columns([2, 5], vertical_alignment="center", gap="medium")
                with left:
                    with st.container(gap="xxsmall"):
                        if item.get("part"):
                            st.badge(part_label(item["part"]), color="orange")
                        st.markdown(f"**{_item_label(item)}**")
                        evidence = _matching_source(item["reason"], sources)
                        if evidence and evidence["url"].startswith(("http://", "https://")):
                            st.link_button(
                                evidence["label"], evidence["url"], icon=":material/arrow_outward:",
                                icon_position="right", key=f"reason_src_{msg_idx}_{row}",
                            )
                        elif evidence:
                            # 앱 안에 들어 있는 문서라 열 수 있는 웹 주소가 없음: 누르면 자료 설명을 보여줍니다.
                            with st.popover(
                                evidence["label"], icon=":material/description:", key=f"reason_src_{msg_idx}_{row}",
                            ):
                                if evidence["title"]:
                                    st.markdown(f"**{evidence['title']}**")
                                    st.caption("앱에 들어 있는 코디 가이드 문서라 열 수 있는 웹 링크가 없어요.")
                                else:
                                    st.caption("추천 이유에 나온 가이드 이름입니다. 참고 자료 목록에서 같은 이름의 문서는 찾지 못했어요.")
                with right:
                    st.markdown(item["reason"])


def _render_shop_expander(items: list, gender_label: str, msg_idx: int) -> None:
    """아이템마다 부위 배지 + 이름 + 쇼핑몰 검색 버튼을 한 줄로 보여주는 카드."""
    entries = []
    for item in items:
        keyword = item.get("shop_keyword") or item.get("name") or ""
        entries.append({
            "part": item.get("part"),
            "label": _item_label(item),
            "search": f"{gender_label} {keyword}".strip() if keyword else "",
        })
    render_shop_links(entries, key_prefix=f"outfit{msg_idx}")


def _render_policy_expander(policy: Optional[dict]) -> None:
    if not policy:
        return
    with st.expander("교환·환불 안내"):
        st.markdown(policy.get("summary", ""))
        st.markdown("자세한 내용은 고객센터에 문의해 주세요.")


def render_size_info(size: Optional[dict]) -> None:
    """size 가 있으면 추천 사이즈+근거+출처를 보여줍니다. None 이면 아무것도 추가하지 않습니다
    (이미 답변 문장 안에 안내가 있다고 가정).

    1팀이 size.top/size.bottom(상의/하의 개별 사이즈)을 추가하면 우선 사용하고,
    없으면(아직 미구현 포함) 기존 size.recommend 로 폴백합니다. top/bottom 중 하나만 있어도
    확인된 쪽만 정상 표시합니다."""
    if not size:
        return
    top = size.get("top")
    bottom = size.get("bottom")
    recommend = size.get("recommend", "")
    basis = size.get("basis", "")

    if top and bottom:
        headline = f"상의 {top} · 하의 {bottom}"
    elif top:
        headline = f"상의 {top}"
    elif bottom:
        headline = f"하의 {bottom}"
    elif recommend:
        headline = f"추천 사이즈 {recommend}"
    else:
        headline = None

    if headline:
        st.markdown(f"**{headline}**" + (f" (근거: {basis})" if basis else ""))
    elif basis:
        st.markdown(f"**사이즈 추천** (근거: {basis})")
    else:
        st.markdown("**사이즈 추천**")

    source = size.get("source")
    if source:
        url = _extract_url(source)
        if url:
            st.markdown(f"[출처]({url})")
        else:
            st.caption(f"출처: {source}")


def _ensure_outfit_image(outfit: dict, items: list, gender_label: str, msg_idx: int) -> Optional[str]:
    """코디 이미지를 메시지당 한 번만 만들고, 결과를 outfit dict 에 저장해 둡니다.

    outfit dict 는 session_state 의 대화 메시지에 그대로 들어 있으므로, 화면이 다시 그려질 때는
    저장된 결과(image_status/image_path)만 쓰고 이미지 생성 API 를 다시 부르지 않습니다.
    (실패했을 때 매 rerun 마다 재시도하거나, 성별을 바꿨다고 지난 코디 이미지를 새로 만드는 일이 없습니다.)
      image_status: "ok" 생성/캐시 성공 · "failed" 실패(카드의 "다시 시도"로만 재시도) ·
                    "off" 사진 생성이 꺼져 있었음(카드의 "사진 만들기"로만 생성)
    "off"/"failed" 는 자동으로 다시 만들지 않습니다. 사진 생성을 나중에 켰을 때 지난 코디 사진이
    한꺼번에 생성돼 비용이 커지는 것을 막기 위함입니다.
    """
    status = outfit.get("image_status")
    if status == "ok":
        return outfit.get("image_path")
    if status in ("failed", "off") or not items:
        return None
    allow = st.session_state.get("allow_images", True)
    image_path = None
    with st.spinner("코디 사진을 만드는 중…"):
        try:
            image_path = generate_outfit_image(items, gender_label, allow_generate=allow, style=outfit.get("style"))
        except Exception:
            image_path = None
    if image_path and os.path.isfile(image_path):
        outfit["image_status"] = "ok"
        outfit["image_path"] = image_path
    else:
        outfit["image_status"] = "failed" if allow else "off"
        outfit["image_path"] = None
    return outfit["image_path"]


def render_outfit_card(
    outfit: dict,
    policy: Optional[dict],
    gender_code: str,
    gender_label: str,
    msg_idx: int,
    shop_urls: dict,
    palette_names: list,
    sources: Optional[list] = None,
) -> Optional[dict]:
    """코디 결과 카드를 그립니다.

    반환값(action)은 app.py 가 처리할 다음 액션입니다:
      {"style": "캐주얼"} / {"exclude_add": True} / None(액션 없음)
    (색상 고정 UI는 제거되어 "locked_colors" action은 더 이상 발생하지 않습니다.)
    """
    items = outfit.get("items") or []
    action = None
    reason = outfit.get("reason")
    if reason:
        st.markdown(reason)
    st.subheader("추천 조합")
    # 답변을 만드는 중(app.py 대기열에 질문이 있음)에는 카드 버튼을 잠급니다. 누르면 화면이 다시
    # 실행되면서 진행 중인 답변 생성이 끊기고 처음부터 다시 돌기 때문입니다.
    busy = "pending_prompt" in st.session_state
    image_path = _ensure_outfit_image(outfit, items, gender_label, msg_idx)
    if image_path and os.path.isfile(image_path):
        st.image(image_path, width="stretch")
    elif outfit.get("image_status") in ("off", "failed"):
        failed = outfit.get("image_status") == "failed"
        allow_now = st.session_state.get("allow_images", True)
        with st.container(horizontal=True, vertical_alignment="center"):
            st.caption("사진을 불러오지 못했습니다." if failed else "사진 생성이 꺼져 있을 때 받은 코디입니다.")
            if allow_now and st.button(
                "다시 시도" if failed else "사진 만들기", key=f"retry_image_{msg_idx}",
                icon=":material/refresh:" if failed else ":material/image:", type="tertiary", disabled=busy,
            ):
                outfit.pop("image_status", None)
                st.rerun()
    # "옷장에 저장"은 코디 사진 바로 아래에 두고, 그 옆에 아이템(색 점 + 이름)을 한 줄로 나열합니다.
    # (사진이 없으면 사진 안내 문구 아래. 화면이 좁으면 다음 줄로 넘어갑니다.)
    # 같은 코디를 여러 번 저장하지 않도록, 저장한 코디는 "저장됨"으로 바꿔 둡니다.
    saved_ids = {saved.get("id") for saved in st.session_state.get("wardrobe", [])}
    already_saved = outfit.get("saved_id") in saved_ids
    with st.container(horizontal=True, vertical_alignment="center", gap="medium", key=f"save_row_{msg_idx}"):
        save_clicked = bool(items) and st.button(
            "옷장에 저장됨" if already_saved else "옷장에 저장", key=f"save_{msg_idx}",
            icon=":material/check:" if already_saved else ":material/bookmark_add:",
            disabled=busy or already_saved,
        )
        # 아이템들을 글 한 덩어리로 묶어, 자리가 모자라면 버튼 옆에서 자연스럽게 다음 줄로 넘어가게 합니다.
        labels = []
        for item in items:
            color = str(item.get("hex") or COLOR_PALETTE.get(item.get("color"), ""))
            chip = f'<span style="display:inline-block;width:0.8em;height:0.8em;border-radius:50%;background:{color};border:1px solid #aaa;margin-right:0.4em"></span>' if re.fullmatch(r"#[0-9a-fA-F]{6}", color) else ""
            labels.append(f'<span style="white-space:nowrap;margin-right:1.2em">{chip}{html.escape(_item_label(item))}</span>')
        if labels:
            st.markdown(f'<div style="line-height:2">{" ".join(labels)}</div>', unsafe_allow_html=True, width="stretch")
    if save_clicked:
        from datetime import date
        from uuid import uuid4
        saved_id = uuid4().hex
        st.session_state.setdefault("wardrobe", []).append({"id": saved_id, "image_path": image_path, "items": [dict(item) for item in items], "style": outfit.get("style") or st.session_state.get("preferred_style"), "date": date.today().isoformat()})
        outfit["saved_id"] = saved_id
        # 새로고침/재실행 후에도 남도록 파일(user_data/wardrobe.json)에 저장합니다.
        save_wardrobe(st.session_state.wardrobe)
        st.toast("옷장에 저장했어요", icon=":material/checkroom:")
        st.rerun()
    # "다른 스타일로 보기" / "다른 코디 보기"는 "아이템별 추천 이유" 바로 위에 둡니다.
    action = render_style_actions(msg_idx) or action
    _render_reason_card(items, sources or [], msg_idx)
    _render_shop_expander(items, gender_label, msg_idx)
    _render_care_expander(items)
    _render_policy_expander(policy)
    return action


def render_style_actions(msg_idx: int) -> Optional[dict]:
    """"다른 스타일로 보기" 버튼들 + "다른 코디 보기". 코디 카드에서 '아이템별 추천 이유' 위에 그립니다.

    반환값: {"style": "캐주얼"} / {"exclude_add": True} / None
    """
    busy = "pending_prompt" in st.session_state  # 답변 생성 중에는 잠금(render_outfit_card 와 같은 이유)
    action = None
    st.markdown("**다른 스타일로 보기**")
    style_cols = st.columns(len(STYLE_OPTIONS))
    for style_label, col in zip(STYLE_OPTIONS, style_cols):
        with col:
            if st.button(style_label, key=f"style_{msg_idx}_{style_label}", width="stretch", disabled=busy):
                action = {"style": style_label}
    if st.button("다른 코디 보기", key=f"another_{msg_idx}", width="stretch", disabled=busy):
        action = {"exclude_add": True}
    return action
