# -*- coding: utf-8 -*-
"""
의류 쇼핑몰 CS 챗봇 RAG 프로젝트 - 공통 설정값 모음

여러 스크립트(build_db.py 등)에서 같이 쓰는 경로/상수를
한 곳에 모아두는 파일입니다.
"""

import os

# ----------------------------------------------------------------------
# 경로 설정
# ----------------------------------------------------------------------
# 이 파일(config.py)의 위치를 기준으로 프로젝트 루트를 계산합니다.
# -> "어디서 실행하든" 항상 같은 경로를 바라보게 하기 위함입니다.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 전처리 결과물(청크) 파일 경로
CHUNKS_PATH = os.path.join(BASE_DIR, "data", "processed", "chunks.jsonl")

# Chroma 벡터 DB가 저장될 폴더 경로 (프로젝트 루트 바로 아래 chroma_db/)
CHROMA_DB_PATH = os.path.join(BASE_DIR, "chroma_db")

# Chroma 컬렉션 이름
COLLECTION_NAME = "clothing_cs_docs"

# OpenAI 임베딩 모델 이름
EMBEDDING_MODEL = "text-embedding-3-small"

# 임베딩 API를 한 번에 호출할 때 묶어서 보낼 청크 개수
EMBEDDING_BATCH_SIZE = 100

# Chroma 컬렉션에서 사용할 벡터 유사도 방식 (코사인 유사도)
SIMILARITY = "cosine"

# RAG 검색/응답 단계에서 사용할 LLM 모델 이름 (build_db.py에서는 아직 사용하지 않음)
# 2026-12-10: gpt-4.1-mini -> gpt-6-luna 로 변경 (되돌릴 때는 "gpt-4.1-mini"로).
# gpt-6-luna는 temperature를 지원하지 않아(기본값 1만 허용) rag.py의 ChatOpenAI 생성부에서
# temperature를 전부 제거했습니다.
LLM_MODEL = "gpt-6-luna"

# Qdrant 벡터 DB가 저장될 폴더 경로 (프로젝트 루트 바로 아래 qdrant_db/, Chroma와는 별도)
QDRANT_PATH = os.path.join(BASE_DIR, "qdrant_db")

# Qdrant 컬렉션 이름
QDRANT_COLLECTION = "clothing_cs_docs"

# RAG 검색 단계에서 어떤 벡터 DB를 쓸지 선택 ("chroma" 또는 "qdrant")
VECTOR_DB = "qdrant"

# 날씨가 이 온도(섭씨) 이상이면 "따뜻한 날씨", 미만이면 "추운 날씨"로 판단
WARM_TEMP_THRESHOLD_C = 15
