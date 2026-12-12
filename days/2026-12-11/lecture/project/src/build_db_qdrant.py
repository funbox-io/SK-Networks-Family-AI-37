# -*- coding: utf-8 -*-
"""
의류 쇼핑몰 CS 챗봇 RAG 프로젝트 - Qdrant 버전 벡터 DB 구축 스크립트

build_db.py(Chroma 버전)와 입력 데이터는 동일하지만,
벡터 저장소로 Qdrant(로컬 폴더 저장 모드)를 사용합니다.

※ 이 스크립트는 "벡터 DB 구축"까지만 담당합니다.
   RAG 검색/응답 로직, Streamlit 화면은 다루지 않습니다.
※ build_db.py / chroma_db 폴더와는 완전히 독립적으로 동작하며,
   그 쪽 파일은 전혀 건드리지 않습니다.
"""

import json
import sys
from collections import Counter

from dotenv import load_dotenv
import os

from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.http import models

from config import (
    CHUNKS_PATH,
    QDRANT_PATH,
    QDRANT_COLLECTION,
    EMBEDDING_MODEL,
    EMBEDDING_BATCH_SIZE,
)

# text-embedding-3-small 모델의 임베딩 벡터 차원
EMBEDDING_DIM = 1536


def load_chunks(path):
    """chunks.jsonl 을 한 줄씩 읽어서 {"text":..., "metadata":{...}} 리스트로 반환합니다."""
    chunks = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            chunks.append(json.loads(line))
    return chunks


def clean_metadata(metadata):
    """
    Qdrant payload에 넣기 좋은 형태로 metadata를 정리합니다.
    - 리스트 값(season, place 등)은 ", "로 이어붙인 문자열로 바꿉니다.
    - 값이 None인 키는 아예 제외합니다(키 자체를 넣지 않음).
    - 그 외 값은 그대로 둡니다.
    (build_db.py의 clean_metadata와 동일한 방식입니다.)
    """
    cleaned = {}
    for key, value in metadata.items():
        if value is None:
            continue
        if isinstance(value, list):
            cleaned[key] = ", ".join(str(v) for v in value)
        else:
            cleaned[key] = value
    return cleaned


def main():
    # 1) .env 로드 후 OPENAI_API_KEY 확인
    load_dotenv()
    api_key = os.environ.get("OPENAI_API_KEY", "")

    if not api_key:
        print(
            "OPENAI_API_KEY가 설정되지 않았습니다. "
            ".env 파일에 OPENAI_API_KEY=... 를 추가해주세요."
        )
        sys.exit(1)

    # 2) 청크 로드
    print(f"청크 파일을 불러오는 중: {CHUNKS_PATH}")
    chunks = load_chunks(CHUNKS_PATH)
    total = len(chunks)
    print(f"총 {total}개 청크를 불러왔습니다.")

    # category별, provider별 개수는 미리 집계해둡니다 (끝나고 표로 출력)
    category_counter = Counter()
    provider_counter = Counter()
    for chunk in chunks:
        meta = chunk.get("metadata", {})
        category_counter[meta.get("category", "(없음)")] += 1
        provider_counter[meta.get("provider", "(없음)")] += 1

    # 3) OpenAI, Qdrant 클라이언트 준비
    client = OpenAI(api_key=api_key)
    # 서버 없이 로컬 폴더에 저장하는 모드
    qdrant_client = QdrantClient(path=QDRANT_PATH)

    # 다시 실행해도 중복 저장되지 않도록, 기존 컬렉션이 있으면 지우고 새로 만듭니다.
    try:
        qdrant_client.delete_collection(QDRANT_COLLECTION)
    except Exception:
        pass
    qdrant_client.create_collection(
        collection_name=QDRANT_COLLECTION,
        vectors_config=models.VectorParams(
            size=EMBEDDING_DIM,
            distance=models.Distance.COSINE,
        ),
    )

    # 4) 배치 단위로 임베딩 생성 + Qdrant에 저장
    processed = 0
    for start in range(0, total, EMBEDDING_BATCH_SIZE):
        batch = chunks[start : start + EMBEDDING_BATCH_SIZE]

        texts = [item["text"] for item in batch]
        response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
        embeddings = [item.embedding for item in response.data]

        points = []
        for i, item in enumerate(batch):
            payload = {"text": item["text"], **clean_metadata(item.get("metadata", {}))}
            points.append(
                models.PointStruct(
                    id=start + i,
                    vector=embeddings[i],
                    payload=payload,
                )
            )

        qdrant_client.upsert(collection_name=QDRANT_COLLECTION, points=points)

        processed += len(batch)
        print(f"{processed}/{total}")

    # 5) 저장 결과 확인
    print()
    collection_info = qdrant_client.get_collection(QDRANT_COLLECTION)
    print(f"저장된 청크 개수: {collection_info.points_count} (전체 청크 수: {total})")

    print()
    print("category별 저장 개수:")
    for category, count in category_counter.most_common():
        print(f"  {category}: {count}")

    print()
    print("provider별 저장 개수:")
    for provider, count in provider_counter.most_common():
        print(f"  {provider}: {count}")

    # 6) 검색 테스트 3개 (category 필터 포함)
    def search_test(label, query_text, category):
        print()
        print(f"[검색 테스트] {label}")
        print(f"  질문: {query_text}")
        query_embedding = (
            client.embeddings.create(model=EMBEDDING_MODEL, input=[query_text])
            .data[0]
            .embedding
        )
        query_filter = models.Filter(
            must=[models.FieldCondition(key="category", match=models.MatchValue(value=category))]
        )
        results = qdrant_client.query_points(
            collection_name=QDRANT_COLLECTION,
            query=query_embedding,
            query_filter=query_filter,
            limit=3,
        ).points
        for rank, point in enumerate(results, start=1):
            payload = point.payload
            title = payload.get("title", "(제목 없음)")
            cat = payload.get("category", "(카테고리 없음)")
            line = f"  {rank}. title={title} / category={cat}"
            if "tpo_id" in payload:
                line += f" / tpo_id={payload['tpo_id']}"
            print(line)

    search_test(
        "환불 기간이 어떻게 돼?",
        "환불 기간이 어떻게 돼?",
        "교환·환불",
    )
    search_test(
        "니트 세탁법",
        "니트 세탁법",
        "세탁·보관",
    )
    search_test(
        "겨울 면접 코디",
        "겨울 면접 코디",
        "상황별코디",
    )


if __name__ == "__main__":
    main()
