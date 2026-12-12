# -*- coding: utf-8 -*-
"""
의류 쇼핑몰 CS 챗봇 RAG 프로젝트 - 전처리(청킹) 스크립트

이 스크립트는 data/ 폴더에 있는 세 종류의 원본 데이터를
RAG에서 바로 쓸 수 있는 "청크(chunk)" 형태로 바꿔주는 역할을 합니다.

- A. txt 5개 파일 (안내문 묶음) -> [문서N] 블록 단위로 쪼개고, 그 안에서 500자씩 슬라이딩 윈도우로 청킹
- B. size_male.csv / size_female.csv (사이즈표) -> '사이즈표 ID' 로 그룹핑해서 그룹 1개를 청크 1개로 만듦
- C. project_authored_tpo_guides.json (상황별 코디 가이드) -> 항목 1개를 청크 1개로 만듦

최종 결과물은 data/processed/chunks.jsonl (한 줄에 청크 하나, JSON) 이고,
동시에 전체 통계를 data/processed/preprocess_report.md 로도 남깁니다.

※ 이 스크립트는 "전처리(청킹)"까지만 담당합니다.
   임베딩, Chroma 저장, RAG 검색/응답 로직은 다루지 않습니다.
"""

import csv
import json
import os
import random
import re
from collections import Counter, defaultdict

# ----------------------------------------------------------------------
# 경로 설정
# ----------------------------------------------------------------------
# 이 파일(preprocess.py)의 위치를 기준으로 프로젝트 루트를 계산합니다.
# -> "어디서 실행하든" 항상 같은 data 폴더를 바라보게 하기 위함입니다.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
PROCESSED_DIR = os.path.join(DATA_DIR, "processed")

TXT_FILES = [
    ("data_01_교환_환불_정책_안내.txt", "교환·환불"),
    ("data_02_소재별_세탁_보관법_안내.txt", "세탁·보관"),
    ("data_03_사이즈_가이드.txt", "사이즈가이드"),
    ("data_04_체형별_코디_추천.txt", "체형별코디"),
    ("data_05_상황별_코디_추천.txt", "상황별코디"),
]

# 청킹 파라미터 (txt 문서용 슬라이딩 윈도우)
CHUNK_SIZE = 500       # 한 청크의 최대 글자 수
CHUNK_STEP = 400       # 다음 청크 시작 위치까지 이동하는 글자 수 (겹침 = 500-400 = 100자)
MIN_CHUNK_LEN = 50     # 이보다 짧은 조각은 의미가 거의 없으므로 버림

# 블록 시작을 찾는 정규식: "[문서1]", "[문서]" 같은 줄을 찾음
BLOCK_START_RE = re.compile(r"^\[문서\d*\]\s*(.*)$")
# 출처 줄을 찾는 정규식
SOURCE_LINE_RE = re.compile(r"^출처\s*:?\s*(.*)$")
# 수집일 줄을 찾는 정규식 (내용상 필요 없지만 구분을 위해 인식만 함)
COLLECTED_LINE_RE = re.compile(r"^수집일\s*:?\s*(.*)$")
# 구분선 전용 줄: '-' 또는 '=' 문자만 3개 이상 반복되는 줄
# (마크다운에서는 '---' 처럼 3자짜리 구분선도 흔히 쓰이므로 5->3으로 완화)
DIVIDER_LINE_RE = re.compile(r"^[-=]{3,}$")
# '#'만 5개 이상 반복되는 줄(해시태그/구분용 줄). 예: "#####"
# (뒤에 텍스트가 붙은 "##### 제목" 같은 마크다운 제목 줄은 건드리지 않음)
HASH_DIVIDER_RE = re.compile(r"^#{5,}$")
# 본문에 광고성 문구가 들어간 줄(짧은 줄일 때만 제거 - 과도한 제거 방지)
AD_LINE_RE = re.compile(r"(광고|협찬|sponsored)", re.IGNORECASE)
# 블로그 광고/구독 유도 문구: 길이 제한 없이 해당 줄 자체를 통째로 제거
AD_KEYWORD_RE = re.compile(
    r"(Advertisement|반응형|728x90|게시글\s*관리|구독하기|이웃\s*추가|"
    r"공감.{0,10}(부탁|눌러주세요)|댓글로\s*남겨주세요|좋아요.{0,10}(부탁|눌러주세요))",
    re.IGNORECASE,
)
# 게시판 메타 라벨(이 라벨이 **, #, * 같은 강조기호로만 감싸여 단독으로 쓰이면
# 그 줄 + 다음 줄(라벨의 값)을 함께 제거. 같은 줄에 값이 붙어 있으면 그 줄만 제거)
BOARD_META_LABELS = ("작성자", "조회", "평점추천", "작성일")
# <br>, <br/> 태그 -> 줄바꿈으로 치환
BR_TAG_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
# 그 외 HTML 태그는 태그만 제거하고 내용은 보존 (예: <b>글자</b> -> 글자)
HTML_TAG_RE = re.compile(r"</?[a-zA-Z][^<>]*>")
# 마크다운 이미지 문법: ![대체텍스트](URL) -> 대체텍스트만 남김
# (대체텍스트 안에 이스케이프된 "\[", "\]" 같은 대괄호가 또 들어있어도
#  안쪽에서 멈추지 않도록 "[^\]]*" 대신 비탐욕(non-greedy) ".+?" 사용.
#  ".+?"는 "]"도 매칭 대상에 포함하므로, 바로 뒤에 "(" 가 와야 멈추는
#  "\]\(" 조합을 만날 때까지 가장 바깥쪽 괄호로 자연스럽게 확장됨)
MD_IMAGE_RE = re.compile(r"!\[(.+?)\]\([^)]*\)")
# 마크다운 링크 문법: [텍스트](http...) -> 텍스트만 남김 (위와 같은 이유로 ".+?" 사용)
MD_LINK_RE = re.compile(r"\[(.+?)\]\(https?[^)]*\)", re.IGNORECASE)
# "관련 글/최신 뉴스" 위젯 줄 판별에 쓰는 보조 정규식들
# (완전한 "[텍스트](http...)" 형태의 링크를 통째로 제거해서 검사용으로만 쓰임)
_WIDGET_FULL_LINK_RE = re.compile(r"!?\[(.+?)\]\(https?[^)]*\)", re.IGNORECASE)
# "[" 없이 "텍스트](http...)" 처럼 깨진 형태라도 걸러내기 위해 URL 괄호만 제거
_WIDGET_BARE_URL_PAREN_RE = re.compile(r"\(https?[^)]*\)", re.IGNORECASE)
# 링크를 지운 뒤 남은 "목록기호/괄호/숫자/날짜/구두점/공백" 같은 꼬리표 문자들
_WIDGET_JUNK_CHARS_RE = re.compile(r"[-|\[\]()0-9./:,\s·]")
# 한글이 포함돼 있는지 확인 (한글이 있으면 실제 설명 문장일 가능성이 높음)
_KOREAN_CHAR_RE = re.compile(r"[가-힣]")
# 티스토리 등에서 "같은 카테고리의 다른 글 목록" 위젯 제목 줄 (예: "#### '일상생활' 카테고리의 다른 글")
CATEGORY_WIDGET_RE = re.compile(r"카테고리의\s*다른\s*글")
# "다른 글을 써보려고" 같은, 다른 글 안내 문장이 들어간 줄
OTHER_POST_RE = re.compile(r"다른\s*글을\s*써보려고")
# 줄 전체(strip 후)가 공백 없이 URL 하나로만 이루어진 줄 (본문 중 상품/블로그 링크가
# 줄 하나를 통째로 차지하는 경우. 블록 메타데이터인 source와는 무관 - source는
# split_into_blocks()에서 별도로 추출되므로 여기서 지워도 영향 없음)
BARE_URL_LINE_RE = re.compile(r"^https?://\S+$", re.IGNORECASE)
# 네이버 블로그 등에서 줄 끝에 쓰이는 "강제 줄바꿈" 표시(백슬래시 2개)
BACKSLASH_BREAK_RE = re.compile(r"\\\\\s*$")


def merge_backslash_continued_lines(raw_lines):
    """
    "[제목 \\\\ \n 업체명\\\\ \n naver.me](url)" 처럼, 상품 카드/관련 링크 하나가
    줄 끝의 "\\\\"(강제 줄바꿈 표시)로 여러 physical 줄에 걸쳐 쪼개진 경우가
    있습니다. 이런 줄은 다음 줄과 합쳐서(표시는 제거) 하나의 줄로 만들어야,
    이후 단계에서 마크다운 링크/위젯 판별을 한 줄 안에서 제대로 할 수 있습니다.
    """
    merged = []
    i = 0
    n = len(raw_lines)
    while i < n:
        line = raw_lines[i]
        while BACKSLASH_BREAK_RE.search(line) and i + 1 < n:
            line = BACKSLASH_BREAK_RE.sub("", line).rstrip() + " " + raw_lines[i + 1].strip()
            i += 1
        merged.append(line)
        i += 1
    return merged
# 정제 후에도 의미 없는(숫자/기호만 남은) 조각을 걸러내기 위한 정규식
GARBAGE_PIECE_RE = re.compile(r"^[\s#\-=|0-9.:,·~%()\[\]]*$")
# 제어문자(눈에 보이지 않는 깨진 문자 등) 제거용
CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def is_table_separator_line(stripped_line):
    """
    마크다운 표의 구분행인지 판단합니다. 예: "| --- | --- |", "|:---|:---:|"
    (셀이 '-', ':', 공백으로만 구성되고 '|'와 '-'가 모두 포함된 줄)
    """
    if "-" not in stripped_line or "|" not in stripped_line:
        return False
    return bool(re.fullmatch(r"[\s:\-|]+", stripped_line))


def is_all_empty_table_row(stripped_line):
    """
    모든 셀이 비어있는 표 행인지 판단합니다. 예: "|     |", "||"
    """
    if "|" not in stripped_line:
        return False
    cells = stripped_line.split("|")
    if len(cells) < 2:
        return False
    return all(cell.strip() == "" for cell in cells)


def is_related_link_widget_line(stripped_line):
    """
    "관련 글/최신 뉴스" 위젯처럼, 줄 전체가 사실상 마크다운 링크 하나
    (+ 목록기호 '-'/'|', 괄호 숫자, 날짜 같은 꼬리표)로만 이루어진 줄인지
    판단합니다. 이런 줄은 실제 본문이 아니라 사이트에서 긁힌 사이드바이므로
    (링크 텍스트만 남기는 게 아니라) 줄 전체를 통째로 삭제해야 합니다.

    예:
    - "| [제목](url)(2) | 2026.11.07 |" -> 위젯 줄 (삭제)
    - "- [\\[종료 기록\\] 제목](url)" -> 위젯 줄 (삭제)
    - "[제목 ... naver.me](url)" (목록기호 없이 링크로만 이루어진 상품 카드) -> 위젯 줄 (삭제)
    - "- 자세한 내용은 [여기](url)에서 확인하세요" -> 위젯 줄 아님(실제 설명 문장이
      더 있으므로 보존하고, 링크 문법만 나중에 벗겨냄)
    """
    if "(http" not in stripped_line.lower():
        return False

    # 완전한 형태의 링크, 그리고 혹시 "[" 없이 깨진 "텍스트](url)" 형태까지
    # 전부 제거해서 "진짜 설명 문장"이 남는지 확인
    remainder = _WIDGET_FULL_LINK_RE.sub("", stripped_line)
    remainder = _WIDGET_BARE_URL_PAREN_RE.sub("", remainder)
    remainder = _WIDGET_JUNK_CHARS_RE.sub("", remainder)

    if remainder == "":
        return True
    # 한글이 전혀 없고 짧은 라틴 문자만 남았다면(도메인 조각 등) 위젯 잔재로 간주
    if not _KOREAN_CHAR_RE.search(remainder) and len(remainder) <= 20:
        return True
    return False


def match_board_meta_label(stripped_line):
    """
    '작성자', '조회', '평점추천', '작성일' 같은 게시판 메타 라벨 줄인지 확인합니다.
    줄에서 '*', '#' 같은 마크다운 강조 기호를 걷어낸 뒤, 라벨로 시작하는지 봅니다.

    반환값: (라벨, 같은 줄에 값이 더 있는지 여부) 또는 매칭 안 되면 None
    - 값이 같은 줄에 있으면(예: "평점추천  추천하기") 그 줄만 지우면 되고
    - 라벨만 단독으로 있으면(예: "**작성자**") 다음 줄(값)까지 같이 지워야 함
    """
    core = re.sub(r"[*#]", "", stripped_line).strip()
    for label in BOARD_META_LABELS:
        if core.startswith(label):
            remainder = core[len(label):].strip()
            has_inline_value = len(remainder) > 0
            return label, has_inline_value
    return None


def clean_body(lines):
    """
    문서 블록의 본문(body) 줄 리스트를 받아서 정제된 하나의 문자열로 만듭니다.

    정제 순서:
    1) 제어문자 제거
    2) <br> 태그 -> 줄바꿈, 그 외 HTML 태그는 벗겨내고 내용만 보존
    3) 줄 단위로 아래 항목을 걸러냄
       - "카테고리의 다른 글" 위젯 제목 줄, "다른 글을 써보려고" 안내 문장 줄
       - 줄 전체가 URL 하나로만 이루어진 줄
       - "관련 글/최신 뉴스" 위젯 줄(마크다운 링크 하나로만 이루어진 목록/표 행)
       - 마크다운 이미지/링크 문법에서 대체텍스트/링크텍스트만 남기고 URL 제거
         (위젯 줄이 아닌, 설명 문장 안에 섞인 링크만 이 단계에서 살아남음)
       - 구분선 전용 줄(---, ===, ##### 등)
       - 블로그 광고/구독 유도 문구 줄(Advertisement, 반응형, 구독하기 등)
       - 짧은 광고/협찬/sponsored 문구 줄
       - 마크다운 표 구분행, 모든 셀이 빈 표 행
       - 게시판 메타 라벨 줄(+ 라벨만 단독일 때는 다음 줄의 값까지 같이 제거)
    4) 각 줄 끝 공백 제거, 연속된 빈 줄은 1개로 축소
    """
    # 1) 제어문자 제거 + <br> 태그를 줄바꿈으로 치환 + 그 외 HTML 태그 벗겨내기
    #    (여러 줄에 걸친 치환이 쉬우므로 먼저 전체를 하나의 텍스트로 합쳐서 처리)
    raw_text = "\n".join(CONTROL_CHAR_RE.sub("", line) for line in lines)
    raw_text = BR_TAG_RE.sub("\n", raw_text)
    raw_text = HTML_TAG_RE.sub("", raw_text)

    # 2) 줄 단위 필터링 (게시판 메타 라벨은 다음 줄까지 같이 지워야 하므로
    #    인덱스를 직접 다루는 while 루프 사용)
    #    "관련 글 위젯" 판별은 마크다운 링크를 "텍스트로 변환"하기 *전에* 해야
    #    하므로(변환 후엔 URL이 사라져서 위젯인지 구분이 안 됨), 링크 변환보다
    #    먼저 검사한다.
    raw_lines = raw_text.split("\n")
    # 줄 끝 "\\\\" 표시로 다음 줄에 이어지는 상품 카드/관련 링크를 한 줄로 합침
    raw_lines = merge_backslash_continued_lines(raw_lines)

    cleaned_lines = []
    i = 0
    n = len(raw_lines)
    while i < n:
        line = raw_lines[i].rstrip()
        stripped = line.strip()

        if stripped == "":
            cleaned_lines.append(line)
            i += 1
            continue

        if CATEGORY_WIDGET_RE.search(stripped):
            # "카테고리의 다른 글" 위젯 제목 줄 삭제 (예: "#### '일상생활' 카테고리의 다른 글")
            i += 1
            continue

        if OTHER_POST_RE.search(stripped):
            # "다른 글을 써보려고" 같은 다른 글 안내 문장 줄 삭제
            i += 1
            continue

        if BARE_URL_LINE_RE.match(stripped):
            # 줄 전체가 URL 하나로만 이루어진 줄 삭제 (블록 메타데이터 source와는
            # 무관 - source는 split_into_blocks()에서 이미 별도로 추출됨)
            i += 1
            continue

        if is_related_link_widget_line(stripped):
            # "관련 글/최신 뉴스" 위젯 줄은 텍스트를 남기지 말고 통째로 삭제
            i += 1
            continue

        # 위젯 줄이 아닌 일반 문장 안의 마크다운 이미지/링크 문법은
        # 텍스트만 남기고 URL을 제거 (이미지 문법을 링크보다 먼저 처리)
        line = MD_IMAGE_RE.sub(r"\1", line)
        line = MD_LINK_RE.sub(r"\1", line)
        stripped = line.strip()

        if DIVIDER_LINE_RE.match(stripped) or HASH_DIVIDER_RE.match(stripped):
            i += 1
            continue

        if AD_KEYWORD_RE.search(stripped):
            i += 1
            continue

        if AD_LINE_RE.search(stripped) and len(stripped) < 30:
            i += 1
            continue

        if is_table_separator_line(stripped) or is_all_empty_table_row(stripped):
            i += 1
            continue

        meta_match = match_board_meta_label(stripped)
        if meta_match is not None:
            _, has_inline_value = meta_match
            if not has_inline_value:
                # 라벨만 단독으로 있는 줄 -> 다음 줄(값)까지 함께 건너뜀
                i += 2
            else:
                # 라벨과 값이 같은 줄에 있는 경우 -> 이 줄만 건너뜀
                i += 1
            continue

        cleaned_lines.append(line)
        i += 1

    # 4) 연속 빈 줄을 1개로 축소, 줄 끝 공백 제거
    body_text = "\n".join(cleaned_lines)
    body_text = re.sub(r"\n{2,}", "\n", body_text)
    return body_text.strip()


def split_into_blocks(raw_text):
    """
    txt 파일 전체 텍스트를 받아서 [문서N] / [문서] 블록 단위로 쪼갭니다.
    각 블록은 {"title":..., "source":..., "body_lines": [...]} 형태의 dict로 반환합니다.

    - 첫 블록이 시작되기 전의 서두 설명 텍스트는 버립니다.
    - title 줄 다음 몇 줄 안에 있는 '출처:' 줄을 source로 저장합니다.
    - '수집일:' 줄은 건너뜁니다(필수 메타데이터 아님).
    - 그 다음 나오는 구분선(-----, =====)은 건너뛰고, 그 이후부터 본문입니다.
    """
    lines = raw_text.splitlines()

    blocks = []
    current_title = None
    current_source = ""
    current_body_lines = []
    # 블록 시작 직후 몇 줄은 '헤더 영역'(출처/수집일/구분선)으로 취급합니다.
    in_header_area = False
    header_lines_checked = 0
    MAX_HEADER_LOOKAHEAD = 5  # title 줄 다음 최대 5줄까지만 출처/수집일을 찾아봄

    def flush_block():
        if current_title is not None:
            blocks.append(
                {
                    "title": current_title,
                    "source": current_source,
                    "body_lines": current_body_lines,
                }
            )

    for line in lines:
        match = BLOCK_START_RE.match(line.strip())
        if match:
            # 새 블록 시작 -> 이전 블록을 저장하고 새로 초기화
            flush_block()
            current_title = match.group(1).strip()
            current_source = ""
            current_body_lines = []
            in_header_area = True
            header_lines_checked = 0
            continue

        if current_title is None:
            # 아직 첫 블록을 못 찾은 상태 -> 서두 설명 텍스트이므로 버림
            continue

        if in_header_area and header_lines_checked < MAX_HEADER_LOOKAHEAD:
            header_lines_checked += 1
            source_match = SOURCE_LINE_RE.match(line.strip())
            if source_match:
                current_source = source_match.group(1).strip()
                continue
            if COLLECTED_LINE_RE.match(line.strip()):
                # 수집일 줄은 참고용이라 그냥 무시
                continue
            if DIVIDER_LINE_RE.match(line.strip()):
                # 헤더 영역이 끝났음을 알리는 구분선 -> 이제부터 본문 시작
                in_header_area = False
                continue
            if line.strip() == "":
                # 헤더 영역 안의 빈 줄은 무시하고 계속 헤더를 찾아봄
                continue
            # 출처/수집일/구분선/빈줄이 아닌 내용이 나오면 헤더 탐색을 끝내고
            # 이 줄부터 바로 본문으로 처리
            in_header_area = False

        current_body_lines.append(line)

    flush_block()
    return blocks


OVERLAP_SIZE = CHUNK_SIZE - CHUNK_STEP  # 100자
# 문장이 끝나는 지점(마침표/물음표/느낌표 뒤 공백)을 찾는 정규식
SENTENCE_END_RE = re.compile(r"(?<=[.!?])\s+")


def split_into_segments(text):
    """
    정제된 본문(text)을 "세그먼트" 리스트로 나눕니다.
    세그먼트는 (구분자, 내용) 튜플이며, 구분자는 이 세그먼트를 이전 세그먼트
    뒤에 이어붙일 때 사이에 넣어야 하는 문자열입니다.

    - 원본 줄바꿈 단위로 먼저 나누고(구분자 "\n")
    - 한 줄이 길면 문장 종결(./?/!) 뒤 공백 기준으로 한 번 더 나눕니다(구분자 " ")

    이렇게 세그먼트 단위로 쪼개두면, 나중에 청킹할 때 "문장 중간"이 아니라
    "세그먼트 경계"에서만 자르게 되어 어미가 끊기는 문제를 줄일 수 있습니다.
    """
    segments = []
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        sentence_parts = [p.strip() for p in SENTENCE_END_RE.split(line) if p.strip()]
        for idx, part in enumerate(sentence_parts):
            sep = "\n" if idx == 0 else " "
            segments.append((sep, part))
    return segments


def build_text_from_segments(seg_list):
    """세그먼트 리스트를 구분자를 살려서 하나의 문자열로 합칩니다."""
    pieces = []
    for idx, (sep, text) in enumerate(seg_list):
        if idx == 0:
            pieces.append(text)
        else:
            pieces.append(sep + text)
    return "".join(pieces)


def is_garbage_piece(piece):
    """정제 후에도 숫자/기호만 남은 의미 없는 조각인지 확인합니다."""
    return bool(GARBAGE_PIECE_RE.match(piece))


def chunk_body_by_segments(text):
    """
    정제된 본문을 문장/줄 경계를 지키면서 500자 단위(겹침 약 100자)로 청킹합니다.

    방식:
    - 본문을 세그먼트 리스트로 나눈 뒤, 세그먼트를 순서대로 누적
    - 누적했을 때 500자를 넘기면, 넘기기 전까지의 내용을 청크로 확정
    - 다음 청크는 방금 확정한 청크의 뒤쪽에서 세그먼트 단위로 최대 100자 정도를
      겹침으로 가져와서 이어서 시작 (세그먼트 경계에서만 자르므로 문장 중간이
      끊기지 않음)
    - 세그먼트 하나가 500자보다 길면(예외 상황) 그 세그먼트만 글자 단위로
      강제 분할 (무한루프 방지용 예외 처리)
    - 각 청크는 strip 후 50자 미만이거나 숫자/기호만 남은 조각이면 버림
    """
    raw_chunks = []
    segments = split_into_segments(text)

    current = []  # 현재 청크에 쌓고 있는 세그먼트 리스트
    current_len = 0

    def added_length(sep, seg_text, has_prev):
        return len(seg_text) + (len(sep) if has_prev else 0)

    for sep, seg_text in segments:
        if len(seg_text) > CHUNK_SIZE:
            # 세그먼트 자체가 너무 길면(예외 케이스) 먼저 지금까지 쌓인 청크를 확정
            if current:
                raw_chunks.append(build_text_from_segments(current))
                current = []
                current_len = 0
            # 그리고 이 세그먼트만 글자 단위로 강제 분할
            start = 0
            seg_len = len(seg_text)
            while start < seg_len:
                raw_chunks.append(seg_text[start : start + CHUNK_SIZE])
                start += CHUNK_STEP
            continue

        extra = added_length(sep, seg_text, bool(current))
        if current and current_len + extra > CHUNK_SIZE:
            # 지금 세그먼트를 넣으면 500자를 넘으므로, 넘기 전까지를 청크로 확정
            raw_chunks.append(build_text_from_segments(current))

            # 다음 청크를 위해 겹침(overlap)용 세그먼트를 뒤에서부터 모음
            # (overlap이 비어있어도 "첫 세그먼트는 무조건 추가"하면 안 되므로,
            #  매번 "지금까지 모은 겹침 길이 + 추가할 세그먼트 길이"가 100자를
            #  넘는지 확인하고, 넘으면 그 세그먼트는 넣지 않고 멈춤. 즉 0자
            #  겹침도 허용함)
            overlap = []
            overlap_len = 0
            for s2, t2 in reversed(current):
                extra2 = len(t2) + (len(s2) if overlap else 0)
                if overlap_len + extra2 > OVERLAP_SIZE:
                    break
                overlap.insert(0, (s2, t2))
                overlap_len += extra2
            current = overlap
            current_len = overlap_len
            extra = added_length(sep, seg_text, bool(current))

            if current and current_len + extra > CHUNK_SIZE:
                # 겹침을 포함해도 500자를 넘으면(겹침 세그먼트 + 새 세그먼트가
                # 둘 다 커서 합이 큰 경우), 겹침을 포기하고 새 세그먼트부터
                # 새 청크를 시작함 (0자 겹침, 500자 초과는 절대 허용하지 않음)
                current = []
                current_len = 0
                extra = added_length(sep, seg_text, bool(current))

        current.append((sep, seg_text))
        current_len += extra

    if current:
        raw_chunks.append(build_text_from_segments(current))

    # 최종 필터링: 너무 짧은 조각, 숫자/기호만 남은 조각은 버림
    final_chunks = []
    for piece in raw_chunks:
        piece = piece.strip()
        if len(piece) < MIN_CHUNK_LEN:
            continue
        if is_garbage_piece(piece):
            continue
        final_chunks.append(piece)

    return final_chunks


def load_txt_files():
    """
    A. txt 5개 파일을 읽어서 [문서N] 블록 단위로 쪼개고,
    각 블록의 정제된 본문을 다시 500자/100자 겹침으로 청킹합니다.

    반환: [{"text": 청크문자열, "metadata": {...}}, ...]
    """
    results = []

    for filename, category in TXT_FILES:
        file_path = os.path.join(DATA_DIR, filename)
        with open(file_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        blocks = split_into_blocks(raw_text)

        for block in blocks:
            title = block["title"]
            source = block["source"]
            body = clean_body(block["body_lines"])

            if not body:
                # 정제 후 본문이 비어있으면 청크를 만들지 않고 스킵
                continue

            # data_02 파일의 '한국소비자원' 블록만 provider가 "팀원2"
            if filename == "data_02_소재별_세탁_보관법_안내.txt" and "한국소비자원" in title:
                provider = "팀원2"
            else:
                provider = "승현"

            for piece in chunk_body_by_segments(body):
                results.append(
                    {
                        "text": piece,
                        "metadata": {
                            "category": category,
                            "source": source,
                            "title": title,
                            "provider": provider,
                            "doc_type": "text",
                        },
                    }
                )

    return results


def read_csv_with_fallback_encoding(file_path):
    """
    CSV를 utf-8-sig로 먼저 읽어보고, UnicodeDecodeError가 나면 cp949로 재시도합니다.
    csv.DictReader를 사용해 컬럼명을 그대로 키로 가진 dict 리스트를 반환합니다.
    """
    for encoding in ("utf-8-sig", "cp949"):
        try:
            with open(file_path, "r", encoding=encoding, newline="") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            return rows
        except UnicodeDecodeError:
            continue

    raise UnicodeDecodeError(
        "utf-8-sig/cp949", b"", 0, 1, f"{file_path} 를 utf-8-sig, cp949 둘 다로 읽지 못했습니다."
    )


def load_size_csvs():
    """
    B. size_male.csv, size_female.csv 를 읽어서 '사이즈표 ID' 로 그룹핑하고,
    그룹 1개 = 청크 1개로 만듦 (500자를 넘어도 절대 분할하지 않음).

    반환: [{"text": 청크문자열, "metadata": {...}}, ...]
    """
    results = []
    csv_files = ["size_male.csv", "size_female.csv"]

    header_cols = [
        "브랜드",
        "성별",
        "표기 체계",
        "원래 사이즈",
        "가슴둘레(cm)",
        "허리둘레(cm)",
        "엉덩이둘레(cm)",
        "한국 상의 사이즈",
        "한국 허리(인치)",
    ]

    for filename in csv_files:
        file_path = os.path.join(DATA_DIR, filename)
        rows = read_csv_with_fallback_encoding(file_path)

        # '사이즈표 ID' 값으로 그룹핑 (원본 순서를 유지하기 위해
        # 등장 순서대로 그룹을 만들어가는 defaultdict + 순서 리스트 사용)
        groups = defaultdict(list)
        group_order = []
        for row in rows:
            size_table_id = row.get("사이즈표 ID", "")
            if size_table_id not in groups:
                group_order.append(size_table_id)
            groups[size_table_id].append(row)

        for size_table_id in group_order:
            group_rows = groups[size_table_id]
            first_row = group_rows[0]
            brand = first_row.get("브랜드", "")
            gender = first_row.get("성별", "")
            system = first_row.get("표기 체계", "")

            # 청크 text 만들기: 요약 줄 + 헤더 줄 + 각 행을 ' | '로 이어붙인 줄
            lines = [f"{brand} {gender} {system} 사이즈표 ({size_table_id})"]
            lines.append(" | ".join(header_cols))
            for row in group_rows:
                values = [row.get(col, "") or "" for col in header_cols]
                lines.append(" | ".join(values))

            text = "\n".join(lines)

            results.append(
                {
                    "text": text,
                    "metadata": {
                        "category": "사이즈가이드",
                        "provider": "팀원1",
                        "doc_type": "size_table",
                        "source": filename,
                        "title": f"{brand} {gender} {system} 사이즈표",
                        "brand": brand,
                        "gender": gender,
                        "system": system,
                        "size_table_id": size_table_id,
                    },
                }
            )

    return results


def load_tpo_json():
    """
    C. project_authored_tpo_guides.json 을 읽어서 항목 1개 = 청크 1개로 만듦.

    반환: [{"text": 청크문자열, "metadata": {...}}, ...]
    """
    file_path = os.path.join(DATA_DIR, "project_authored_tpo_guides.json")
    with open(file_path, "r", encoding="utf-8") as f:
        items = json.load(f)

    results = []
    for item in items:
        tpo_id = item.get("id", "")
        occasion = item.get("occasion", "")
        season = item.get("season", [])
        place = item.get("place", [])
        outfit = item.get("outfit", "")
        reason = item.get("reason", "")
        check = item.get("check", "")

        text = f"[{occasion} 코디]\n코디: {outfit}\n이유: {reason}\n확인사항: {check}"
        title = f"{occasion} 코디 가이드 ({'/'.join(season)}, {'/'.join(place)})"

        results.append(
            {
                "text": text,
                "metadata": {
                    "category": "상황별코디",
                    "provider": "팀원3",
                    "doc_type": "tpo_guide",
                    "source": "project_authored_tpo_guides.json",
                    "title": title,
                    # outfit_reference_images.json의 키와 동일한 값 -> 나중에 RAG
                    # 단계에서 참고 이미지를 매칭할 때 사용
                    "tpo_id": tpo_id,
                    "occasion": occasion,
                    "season": season,
                    "place": place,
                },
            }
        )

    return results


def save_chunks_jsonl(chunks, output_path):
    """
    청크 리스트를 jsonl(한 줄에 하나씩 JSON) 형식으로 저장합니다.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")


# 정제 보강 "이전"(원래 슬라이딩 윈도우 + 기본 정제) 버전으로 생성했던
# chunks.jsonl(총 2,333개 청크)을 같은 기준으로 측정해둔 결과입니다.
# 정제를 보강한 뒤 같은 지표를 다시 측정해서 얼마나 줄었는지 비교하는 데 씁니다.
BEFORE_CLEAN_STATS = {
    "총 청크 수": 2333,
    "광고/구독 문구 포함 줄 수": 92,
    "<br> 태그 잔존 수": 956,
    "마크다운 표 구분줄 잔존 수": 156,
    "마크다운 이미지/링크 문법 잔존 수": 0,
    "120자 미만 청크 수": 45,
}

# "정제 전/후 비교"에 쓰는 지표를 같은 기준으로 다시 계산하기 위한 정규식
# (clean_body에서 쓰는 정규식과 별개로, 최종 결과물에 잔존하는지 "검증"하는 용도)
_QC_AD_KEYWORD_RE = AD_KEYWORD_RE
_QC_BR_TAG_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
_QC_MD_TABLE_SEP_RE = re.compile(r"^\|?\s*[-:]+\s*(\|\s*[-:]+\s*)+\|?\s*$")
# 중첩된 "\[", "\]" 때문에 매칭이 실패하는 경우까지 놓치지 않도록, 완전한
# "[텍스트](url)" 형태 매칭 대신 "이미지 시작(![)" 또는 "링크 닫힘+URL 괄호(](http)"
# 흔적이 남아있는지 자체를 검사 (더 보수적으로, 잔존 여부를 과소평가하지 않음)
_QC_MD_IMAGE_LINK_RE = re.compile(r"!\[|\]\(https?", re.IGNORECASE)


def compute_quality_metrics(chunks):
    """
    최종 청크들을 대상으로 "정제가 얼마나 잘 됐는지" 확인하는 지표를 계산합니다.
    (BEFORE_CLEAN_STATS와 같은 기준으로 측정해야 전/후 비교가 의미 있습니다.)
    """
    ad_lines = 0
    br_count = 0
    md_table_sep_lines = 0
    md_image_link_count = 0
    short_chunks = 0

    for c in chunks:
        text = c["text"]
        if len(text) < 120:
            short_chunks += 1
        br_count += len(_QC_BR_TAG_RE.findall(text))
        md_image_link_count += len(_QC_MD_IMAGE_LINK_RE.findall(text))
        for line in text.split("\n"):
            if _QC_AD_KEYWORD_RE.search(line):
                ad_lines += 1
            if _QC_MD_TABLE_SEP_RE.match(line.strip()):
                md_table_sep_lines += 1

    return {
        "총 청크 수": len(chunks),
        "광고/구독 문구 포함 줄 수": ad_lines,
        "<br> 태그 잔존 수": br_count,
        "마크다운 표 구분줄 잔존 수": md_table_sep_lines,
        "마크다운 이미지/링크 문법 잔존 수": md_image_link_count,
        "120자 미만 청크 수": short_chunks,
    }


def build_report(chunks):
    """
    청크 리스트 전체를 분석해서 통계 보고서(문자열 리스트, 줄 단위)를 만듭니다.
    같은 내용을 콘솔 출력과 markdown 파일 저장에 공통으로 사용합니다.
    """
    lines = []

    total = len(chunks)
    lines.append(f"# 전처리(청킹) 결과 보고서\n")
    lines.append(f"전체 청크 수: **{total}**\n")

    # 1) 카테고리별 청크 수와 비율
    category_counter = Counter(c["metadata"].get("category", "") for c in chunks)
    lines.append("## 1. 카테고리별 청크 수 / 비율\n")
    lines.append("| 카테고리 | 청크 수 | 비율(%) |")
    lines.append("|---|---|---|")
    for category, count in category_counter.most_common():
        ratio = count / total * 100 if total else 0
        lines.append(f"| {category} | {count} | {ratio:.1f}% |")
    lines.append("")

    # 2) provider별 청크 수
    provider_counter = Counter(c["metadata"].get("provider", "") for c in chunks)
    lines.append("## 2. provider별 청크 수\n")
    lines.append("| provider | 청크 수 |")
    lines.append("|---|---|")
    for provider, count in provider_counter.most_common():
        lines.append(f"| {provider} | {count} |")
    lines.append("")

    # 3) doc_type별 청크 수
    doc_type_counter = Counter(c["metadata"].get("doc_type", "") for c in chunks)
    lines.append("## 3. doc_type별 청크 수\n")
    lines.append("| doc_type | 청크 수 |")
    lines.append("|---|---|")
    for doc_type, count in doc_type_counter.most_common():
        lines.append(f"| {doc_type} | {count} |")
    lines.append("")

    # 4) 청크 길이 최소/평균/최대 (전체 + doc_type별)
    lines.append("## 4. 청크 길이(글자 수) 통계\n")

    def length_stats(chunk_list):
        lens = [len(c["text"]) for c in chunk_list]
        if not lens:
            return 0, 0.0, 0
        return min(lens), sum(lens) / len(lens), max(lens)

    overall_min, overall_avg, overall_max = length_stats(chunks)
    lines.append("| 구분 | 최소 | 평균 | 최대 |")
    lines.append("|---|---|---|---|")
    lines.append(f"| 전체 | {overall_min} | {overall_avg:.1f} | {overall_max} |")

    chunks_by_doc_type = defaultdict(list)
    for c in chunks:
        chunks_by_doc_type[c["metadata"].get("doc_type", "")].append(c)
    for doc_type, chunk_list in chunks_by_doc_type.items():
        d_min, d_avg, d_max = length_stats(chunk_list)
        lines.append(f"| {doc_type} | {d_min} | {d_avg:.1f} | {d_max} |")
    lines.append("")

    # text(doc_type) 청크는 500자를 넘으면 안 됨 (size_table은 그룹을 쪼개지
    # 않는다는 별도 규칙이 있으므로 500자를 넘어도 정상이라 검사 대상에서 뺌)
    text_chunks = chunks_by_doc_type.get("text", [])
    over_limit = [c for c in text_chunks if len(c["text"]) > CHUNK_SIZE]
    lines.append(
        f"- text 청크 중 {CHUNK_SIZE}자 초과 개수: **{len(over_limit)}건** "
        f"({'정상' if not over_limit else '문제 있음'})\n"
    )

    # 5) category / source / title 빈 값 체크
    lines.append("## 5. 필수 메타데이터(category/source/title) 빈 값 체크\n")
    empty_counts = {"category": 0, "source": 0, "title": 0}
    empty_examples = {"category": [], "source": [], "title": []}
    for c in chunks:
        meta = c["metadata"]
        for key in ("category", "source", "title"):
            value = meta.get(key, None)
            if value is None or value == "":
                empty_counts[key] += 1
                if len(empty_examples[key]) < 3:
                    empty_examples[key].append(meta)

    lines.append("| 필드 | 빈 값 개수 |")
    lines.append("|---|---|")
    for key in ("category", "source", "title"):
        lines.append(f"| {key} | {empty_counts[key]} |")
    lines.append("")

    any_empty = any(v > 0 for v in empty_counts.values())
    if any_empty:
        lines.append("**경고: 비어있는 필수 메타데이터가 발견되었습니다. 원인 추정:**\n")
        for key in ("category", "source", "title"):
            if empty_counts[key] > 0:
                lines.append(f"- `{key}` 가 비어있는 청크 {empty_counts[key]}건 발견.")
                if key == "source":
                    lines.append(
                        "  (txt 문서 블록에 '출처:' 줄이 없거나 형식이 달라 source를 못 찾은 경우로 추정됩니다.)"
                    )
                for example_meta in empty_examples[key]:
                    lines.append(f"  - 예시 metadata: {example_meta}")
        lines.append("")
    else:
        lines.append("비어있는 필수 메타데이터 없음 (정상).\n")

    # 6) 정제 전/후 비교 (광고/구독 문구, <br> 태그, 표 구분줄, 이미지/링크 문법,
    #    120자 미만 청크 수가 정제 보강 이후 얼마나 줄었는지 확인)
    lines.append("## 6. 정제 전/후 비교\n")
    after_stats = compute_quality_metrics(chunks)
    lines.append("| 지표 | 정제 전 | 정제 후 |")
    lines.append("|---|---|---|")
    for key in BEFORE_CLEAN_STATS:
        lines.append(f"| {key} | {BEFORE_CLEAN_STATS[key]} | {after_stats[key]} |")
    lines.append("")
    lines.append(
        "(정제 전 수치는 정제 보강 이전 버전의 chunks.jsonl을 동일 기준으로 측정한 결과입니다. "
        "'총 청크 수'는 정제가 더 깨끗해지면서 일부 청크가 통합/소멸되어 달라질 수 있습니다.)\n"
    )

    # 7) 전체 청크 수 vs 기대치 비교
    lines.append("## 7. 전체 청크 수 vs 기대치 비교\n")
    expected_total = 1820 + 496 + 10
    text_count = doc_type_counter.get("text", 0)
    size_count = doc_type_counter.get("size_table", 0)
    tpo_count = doc_type_counter.get("tpo_guide", 0)
    diff = total - expected_total
    lines.append(f"- 실제 전체 청크 수: {total} (text={text_count}, size_table={size_count}, tpo_guide={tpo_count})")
    lines.append(f"- 기대치(약): {expected_total} (text 약 1,820 + CSV 약 496 + TPO 10)")
    lines.append(f"- 차이: {diff:+d}")
    if abs(diff) > expected_total * 0.2:
        lines.append(
            "- 차이가 20% 이상으로 큽니다. 실제 원본 텍스트 분량, 문서 블록 수, "
            "또는 사이즈표 그룹(사이즈표 ID) 개수가 처음 추정치와 다를 수 있습니다."
        )
    else:
        lines.append("- 기대치와 큰 차이가 없는 합리적인 수준입니다.")
    lines.append("")

    # 8) 무작위 샘플 10개
    lines.append("## 8. 무작위 샘플 10개\n")
    rng = random.Random(42)  # 시드 고정 -> 매번 같은 샘플이 뽑히도록 함
    sample_size = min(10, total)
    samples = rng.sample(chunks, sample_size) if total else []
    for i, c in enumerate(samples, start=1):
        text_preview = c["text"] if len(c["text"]) <= 200 else c["text"][:200] + "..."
        lines.append(f"### 샘플 {i}\n")
        lines.append(f"- metadata: {c['metadata']}")
        lines.append(f"- text(앞부분): {text_preview}")
        lines.append("")

    return lines, samples


def main():
    """
    전체 전처리 파이프라인을 실행합니다.
    1) A/B/C 세 로더로 청크를 만들고
    2) 하나로 합쳐서 jsonl로 저장하고
    3) 통계를 콘솔 + markdown 보고서로 출력합니다.
    """
    txt_chunks = load_txt_files()
    size_chunks = load_size_csvs()
    tpo_chunks = load_tpo_json()

    all_chunks = txt_chunks + size_chunks + tpo_chunks

    jsonl_path = os.path.join(PROCESSED_DIR, "chunks.jsonl")
    save_chunks_jsonl(all_chunks, jsonl_path)

    report_lines, samples = build_report(all_chunks)

    # 콘솔 출력
    print("\n".join(report_lines))

    # markdown 파일로도 저장
    report_path = os.path.join(PROCESSED_DIR, "preprocess_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    print(f"\n[완료] 청크 jsonl 저장 위치: {jsonl_path}")
    print(f"[완료] 보고서 저장 위치: {report_path}")


if __name__ == "__main__":
    main()
