# -*- coding: utf-8 -*-
"""
전처리(청킹) 결과물(data/processed/chunks.jsonl) 검증 테스트.

전처리 로직을 다시 구현하지 않고, 이미 생성된 chunks.jsonl 과
원본 CSV를 각각 읽어서 서로 일치하는지만 확인한다.
"""

import csv
import json
import re
import warnings
from collections import defaultdict
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHUNKS_PATH = DATA_DIR / "processed" / "chunks.jsonl"

HEADER_COLS = [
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


def read_csv_with_fallback_encoding(file_path):
    for encoding in ("utf-8-sig", "cp949"):
        try:
            with open(file_path, "r", encoding=encoding, newline="") as f:
                reader = csv.DictReader(f)
                return list(reader)
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError(
        "utf-8-sig/cp949", b"", 0, 1, f"{file_path} 를 utf-8-sig, cp949 둘 다로 읽지 못했습니다."
    )


@pytest.fixture(scope="module")
def chunks():
    assert CHUNKS_PATH.exists(), f"chunks.jsonl 이 존재하지 않습니다: {CHUNKS_PATH}"
    result = []
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                result.append(json.loads(line))
            except json.JSONDecodeError as e:
                pytest.fail(f"{line_no}번째 줄 JSON 파싱 실패: {e}")
    return result


@pytest.fixture(scope="module")
def tpo_guide_ids():
    """data/project_authored_tpo_guides.json 의 'id' 값 집합."""
    path = DATA_DIR / "project_authored_tpo_guides.json"
    with open(path, "r", encoding="utf-8") as f:
        items = json.load(f)
    return {item.get("id") for item in items}


@pytest.fixture(scope="module")
def size_csv_groups():
    """
    size_male.csv / size_female.csv 를 다시 읽어서
    {filename: {size_table_id: [row, ...]}} 형태로 반환.
    """
    groups_by_file = {}
    for filename in ("size_male.csv", "size_female.csv"):
        rows = read_csv_with_fallback_encoding(DATA_DIR / filename)
        groups = defaultdict(list)
        for row in rows:
            groups[row.get("사이즈표 ID", "")].append(row)
        groups_by_file[filename] = groups
    return groups_by_file


# ----------------------------------------------------------------------
# 1. 메타데이터 필수 항목 누락 없음
# ----------------------------------------------------------------------

def _is_nonempty_str(value):
    return isinstance(value, str) and value != ""


def test_common_metadata_fields_present(chunks):
    missing = []
    for i, chunk in enumerate(chunks):
        meta = chunk.get("metadata", {})
        for key in ("category", "source", "title", "provider", "doc_type"):
            if not _is_nonempty_str(meta.get(key)):
                missing.append((i, key, meta.get(key)))
    assert not missing, f"공통 메타데이터 누락/빈값 {len(missing)}건 (예: {missing[:5]})"


def test_size_table_metadata_fields_present(chunks):
    missing = []
    for i, chunk in enumerate(chunks):
        meta = chunk.get("metadata", {})
        if meta.get("doc_type") != "size_table":
            continue
        for key in ("brand", "gender", "system", "size_table_id"):
            if not _is_nonempty_str(meta.get(key)):
                missing.append((i, key, meta.get(key)))
    assert not missing, f"size_table 메타데이터 누락/빈값 {len(missing)}건 (예: {missing[:5]})"


def test_tpo_guide_tpo_id_matches_source_json(chunks, tpo_guide_ids):
    """
    tpo_guide 청크 metadata에 tpo_id(= project_authored_tpo_guides.json의 "id",
    outfit_reference_images.json 키와 동일)가 존재/비어있지 않은지, 그리고
    chunks.jsonl의 tpo_id 집합이 원본 JSON의 id 집합과 정확히 일치하는지 확인.
    """
    tpo_chunks = [c for c in chunks if c["metadata"].get("doc_type") == "tpo_guide"]

    missing = [
        i for i, c in enumerate(tpo_chunks)
        if not _is_nonempty_str(c["metadata"].get("tpo_id"))
    ]
    assert not missing, f"tpo_id가 없거나 빈 값인 tpo_guide 청크 {len(missing)}건"

    chunk_ids = {c["metadata"].get("tpo_id") for c in tpo_chunks}
    assert chunk_ids == tpo_guide_ids, (
        f"chunks.jsonl의 tpo_id 집합과 원본 JSON의 id 집합이 다릅니다.\n"
        f"chunks에만 있음: {chunk_ids - tpo_guide_ids}\n"
        f"원본에만 있음: {tpo_guide_ids - chunk_ids}"
    )


def test_tpo_guide_metadata_fields_present(chunks):
    missing = []
    for i, chunk in enumerate(chunks):
        meta = chunk.get("metadata", {})
        if meta.get("doc_type") != "tpo_guide":
            continue
        if "occasion" not in meta or not _is_nonempty_str(meta.get("occasion")):
            missing.append((i, "occasion", meta.get("occasion")))
        for key in ("season", "place"):
            value = meta.get(key)
            if not isinstance(value, list) or len(value) == 0:
                missing.append((i, key, value))
    assert not missing, f"tpo_guide 메타데이터 누락/빈값 {len(missing)}건 (예: {missing[:5]})"


# ----------------------------------------------------------------------
# 2. CSV 표가 중간에 잘리지 않음
# ----------------------------------------------------------------------

def test_size_table_chunk_count_matches_csv_groups(chunks, size_csv_groups):
    expected_total = sum(len(groups) for groups in size_csv_groups.values())
    actual_total = sum(1 for c in chunks if c["metadata"].get("doc_type") == "size_table")
    assert actual_total == expected_total, (
        f"size_table 청크 수({actual_total})가 CSV 고유 사이즈표 ID 총합({expected_total})과 다릅니다."
    )


def test_size_table_chunks_not_split_and_rows_intact(chunks, size_csv_groups):
    """
    각 size_table 청크를 size_table_id로 찾아서, text 안의 데이터 줄 수가
    원본 CSV 그룹의 행 개수와 정확히 일치하는지 확인한다 (표 분할/잘림 방지).
    """
    size_chunks = [c for c in chunks if c["metadata"].get("doc_type") == "size_table"]

    # size_table_id 별로 이 id가 어느 파일(csv) 그룹에 속하는지 찾기 위한 역색인
    id_to_file_group = {}
    for filename, groups in size_csv_groups.items():
        for size_table_id, rows in groups.items():
            id_to_file_group[(filename, size_table_id)] = rows

    mismatches = []
    not_found = []
    duplicate_check = defaultdict(int)

    for chunk in size_chunks:
        meta = chunk["metadata"]
        source = meta.get("source")
        size_table_id = meta.get("size_table_id")
        duplicate_check[(source, size_table_id)] += 1

        key = (source, size_table_id)
        rows = id_to_file_group.get(key)
        if rows is None:
            not_found.append(key)
            continue

        expected_row_count = len(rows)

        text_lines = chunk["text"].split("\n")
        # 첫 줄: 요약 줄, 둘째 줄: 헤더 줄, 그 이후: 데이터 줄
        actual_data_line_count = len(text_lines) - 2

        if actual_data_line_count != expected_row_count:
            mismatches.append(
                {
                    "size_table_id": size_table_id,
                    "source": source,
                    "expected_rows": expected_row_count,
                    "actual_data_lines": actual_data_line_count,
                }
            )

    duplicates = [k for k, v in duplicate_check.items() if v > 1]

    assert not not_found, f"CSV에서 찾을 수 없는 size_table_id {len(not_found)}건: {not_found[:5]}"
    assert not duplicates, f"같은 size_table_id가 여러 청크로 중복 생성됨: {duplicates[:5]}"
    assert not mismatches, (
        f"표가 잘렸거나 데이터 줄 수가 일치하지 않는 size_table 청크 {len(mismatches)}건 "
        f"(예: {mismatches[:5]})"
    )


def test_size_table_header_line_present(chunks):
    """
    size_table 청크의 두 번째 줄이 CSV 헤더 컬럼들로 구성된 헤더 줄인지 확인.
    """
    expected_header_line = " | ".join(HEADER_COLS)
    bad = []
    for chunk in chunks:
        if chunk["metadata"].get("doc_type") != "size_table":
            continue
        lines = chunk["text"].split("\n")
        if len(lines) < 2 or lines[1] != expected_header_line:
            bad.append(chunk["metadata"].get("size_table_id"))
    assert not bad, f"헤더 줄이 예상과 다른 size_table 청크: {bad[:5]}"


# ----------------------------------------------------------------------
# 3. 청크 길이 범위 확인
# ----------------------------------------------------------------------

def test_text_doc_type_length_range(chunks):
    bad = [
        (c["metadata"].get("title"), len(c["text"]))
        for c in chunks
        if c["metadata"].get("doc_type") == "text"
        and not (50 <= len(c["text"]) <= 520)
    ]
    assert not bad, f"text 청크 길이가 50~520자 범위를 벗어남 {len(bad)}건 (예: {bad[:5]})"


def test_size_table_and_tpo_guide_min_length(chunks):
    bad = [
        (c["metadata"].get("doc_type"), c["metadata"].get("title"), len(c["text"]))
        for c in chunks
        if c["metadata"].get("doc_type") in ("size_table", "tpo_guide")
        and len(c["text"]) < 50
    ]
    assert not bad, f"size_table/tpo_guide 청크 중 50자 미만인 것이 있음 {len(bad)}건 (예: {bad[:5]})"


# ----------------------------------------------------------------------
# 4. 전체 청크 수 기대치 비교 (경고만, 하드 실패 아님)
# ----------------------------------------------------------------------

def test_total_chunk_count_roughly_expected(chunks):
    expected_total = 2330  # 대략적인 기대치
    actual_total = len(chunks)
    diff_ratio = abs(actual_total - expected_total) / expected_total
    if diff_ratio > 0.5:
        warnings.warn(
            UserWarning(
                f"전체 청크 수({actual_total})가 기대치({expected_total})와 50% 이상 차이가 있습니다."
            )
        )
    # 하드 assert 없음 (경고만 출력)
    assert True


# ----------------------------------------------------------------------
# 5. 정제(clean) 보강 검증: 광고/구독 문구, <br>, 표 구분줄, 마크다운 이미지/링크
# ----------------------------------------------------------------------

AD_SUBSCRIBE_KEYWORDS = [
    "Advertisement",
    "반응형",
    "728x90",
    "게시글 관리",
    "구독하기",
    "이웃추가",
    "이웃 추가",
    "댓글로 남겨주세요",
]

# "공감"/"좋아요" + 요청 어미("부탁"/"눌러주세요")가 같은 줄에 함께 나오면
# 블로그 구독 유도 문구로 간주한다.
REQUEST_VERB_RE = re.compile(r"(부탁|눌러주세요)")


def _find_ad_subscribe_lines(text):
    bad_lines = []
    for line in text.split("\n"):
        if any(kw in line for kw in AD_SUBSCRIBE_KEYWORDS):
            bad_lines.append(line)
            continue
        if ("공감" in line or "좋아요" in line) and REQUEST_VERB_RE.search(line):
            bad_lines.append(line)
    return bad_lines


def test_no_ad_or_subscribe_lines_remaining(chunks):
    offenders = []
    for chunk in chunks:
        bad_lines = _find_ad_subscribe_lines(chunk["text"])
        if bad_lines:
            offenders.append((chunk["metadata"].get("title"), bad_lines[:2]))
    assert not offenders, f"광고/구독 유도 문구가 남아있는 청크 {len(offenders)}건 (예: {offenders[:5]})"


def test_no_br_tag_remaining(chunks):
    offenders = [
        chunk["metadata"].get("title")
        for chunk in chunks
        if "<br>" in chunk["text"] or "<br/>" in chunk["text"] or "<br />" in chunk["text"]
    ]
    assert not offenders, f"<br> 태그가 남아있는 청크 {len(offenders)}건 (예: {offenders[:5]})"


# 줄 전체가 파이프/대시/콜론/공백으로만 구성되고 대시를 포함하는 경우만
# 마크다운 표 구분행(| --- | --- |)으로 간주한다.
# (team-lead가 제안한 r"\|[\s:-]+\|" 는 "| XS |  | 59~62 |" 같은 size_table
#  청크의 "빈 셀" 데이터 줄까지 오탐하므로, 줄 전체가 구분자 문자로만 이루어진
#  경우만 검사하도록 더 정확하게 구현함.)
MD_TABLE_SEPARATOR_LINE_RE = re.compile(r"^[\s|:-]+$")


def test_no_markdown_table_separator_line_remaining(chunks):
    offenders = []
    for chunk in chunks:
        for line in chunk["text"].split("\n"):
            stripped = line.strip()
            if (
                stripped
                and "-" in stripped
                and "|" in stripped
                and MD_TABLE_SEPARATOR_LINE_RE.match(stripped)
            ):
                offenders.append((chunk["metadata"].get("title"), stripped))
                break
    assert not offenders, f"마크다운 표 구분행이 남아있는 청크 {len(offenders)}건 (예: {offenders[:5]})"


def test_no_markdown_image_or_link_syntax_remaining(chunks):
    offenders = []
    for chunk in chunks:
        text = chunk["text"]
        if "![" in text or "](http" in text:
            offenders.append((chunk["metadata"].get("title"), chunk["metadata"].get("source")))
    assert not offenders, (
        f"마크다운 이미지/링크 문법(![...]( 또는 ](http )이 남아있는 청크 {len(offenders)}건 "
        f"(예: {offenders[:5]})"
    )


# ----------------------------------------------------------------------
# 6. 정제 마지막 보강 검증: "다른 글" 안내 문구, 단독 URL 줄 잔존
# ----------------------------------------------------------------------

STANDALONE_URL_LINE_RE = re.compile(r"^https?://\S+$")


def test_no_category_other_posts_line_remaining(chunks):
    offenders = [
        chunk["metadata"].get("title")
        for chunk in chunks
        if any("카테고리의 다른 글" in line for line in chunk["text"].split("\n"))
    ]
    assert not offenders, f"'카테고리의 다른 글' 문구가 남아있는 청크 {len(offenders)}건 (예: {offenders[:5]})"


def test_no_other_posts_announcement_line_remaining(chunks):
    offenders = [
        chunk["metadata"].get("title")
        for chunk in chunks
        if any("다른 글을 써보려고" in line for line in chunk["text"].split("\n"))
    ]
    assert not offenders, f"'다른 글을 써보려고' 문구가 남아있는 청크 {len(offenders)}건 (예: {offenders[:5]})"


def test_no_standalone_url_line_remaining(chunks):
    """
    text 안의 각 줄(줄바꿈 split 후 strip)이 http(s):// 로 시작하고 공백 없이
    URL 하나로만 이루어진 줄이 남아있지 않은지 확인한다.
    metadata의 source 필드는 검사 대상이 아니다(원래 URL이 정상적으로 들어있는 필드).
    """
    offenders = []
    for chunk in chunks:
        for line in chunk["text"].split("\n"):
            stripped = line.strip()
            if stripped and STANDALONE_URL_LINE_RE.match(stripped):
                offenders.append((chunk["metadata"].get("title"), stripped))
                break
    assert not offenders, f"단독 URL 줄이 남아있는 청크 {len(offenders)}건 (예: {offenders[:5]})"


def test_text_chunks_rarely_start_mid_sentence(chunks):
    """
    text 청크가 '니다/습니다/요/다' 같은 어미로 "시작"하면 문장 중간부터
    끊긴 것일 가능성이 있다. 완전히 0건을 강제하기는 어려우므로(예: '다만'으로
    시작하는 정상 문장도 있음) 비율이 10% 이상일 때만 경고하고 통과시킨다.
    """
    mid_sentence_endings = ("니다", "습니다", "요", "다")
    text_chunks = [c for c in chunks if c["metadata"].get("doc_type") == "text"]

    hit_count = sum(
        1
        for c in text_chunks
        if c["text"].lstrip().startswith(mid_sentence_endings)
    )
    total = len(text_chunks)
    ratio = hit_count / total if total else 0.0

    if ratio >= 0.1:
        warnings.warn(
            UserWarning(
                f"문장 중간 시작으로 보이는 text 청크 비율이 {ratio:.1%} "
                f"({hit_count}/{total})로 10% 이상입니다."
            )
        )
    # 하드 assert 없음 (경고만 출력)
    assert True
