"""고객 응대 RAG 에이전트 — LangGraph : 질문 → 검색(retrieve, ChromaDB) → 답변 생성(generate, LLM)

- 벡터 저장소 : build_vectordb.py 가 만든 chroma_db/ (data/manual.txt 의 조각들)
- OPENAI_API_KEY 가 있으면 OpenAI 임베딩 · 채팅 모델을 쓴다
- DEMO_MODE=1 (🧪 키 없이 연습) : 글자 2~3그램 해싱 임베딩 + 찾은 문서에서 질문과 가장 겹치는 줄을 답으로 고른다
"""
import hashlib
import math
import os
import re
from functools import lru_cache
from pathlib import Path
from typing import TypedDict

from chromadb.config import Settings
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
from langgraph.graph import END, START, StateGraph

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")                    # OPENAI_API_KEY (.env 는 저장소 · 이미지에 넣지 않는다)

CHROMA_DIR = BASE_DIR / "chroma_db"
COLLECTION = "manual"
TOP_K = 3
CHAT_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
DEMO = os.getenv("DEMO_MODE") == "1"


class HashEmbeddings(Embeddings):
    """🧪 연습용 임베딩 — 글자 2~3그램을 512칸에 해싱해 센 뒤 길이 1로 맞춘다 (뜻이 아니라 '겹치는 글자' 를 본다)"""
    dim = 512

    def _vec(self, text):
        t = re.sub(r"\s+", " ", text.strip())
        v = [0.0] * self.dim
        for n in (2, 3):
            for i in range(len(t) - n + 1):
                g = t[i:i + n]
                if g.strip():
                    v[int(hashlib.md5(g.encode()).hexdigest(), 16) % self.dim] += 1.0
        norm = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / norm for x in v]

    def embed_documents(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


def get_embeddings():
    if DEMO:
        return HashEmbeddings()
    from langchain_openai import OpenAIEmbeddings
    return OpenAIEmbeddings(model=EMBED_MODEL)


@lru_cache(maxsize=1)
def get_vectorstore():
    return Chroma(collection_name=COLLECTION, embedding_function=get_embeddings(),
                  persist_directory=str(CHROMA_DIR),
                  client_settings=Settings(anonymized_telemetry=False, is_persistent=True))


class AgentState(TypedDict, total=False):
    question: str        # 사용자 질문
    docs: list[str]      # 검색된 매뉴얼 조각
    answer: str          # 최종 답변


def retrieve(state: AgentState) -> AgentState:
    hits = get_vectorstore().similarity_search(state["question"], k=TOP_K)
    return {"docs": [d.page_content for d in hits]}


PROMPT = """너는 온라인 강의 서비스의 고객 상담원이다.
아래 [매뉴얼] 내용만 근거로 짧고 정확하게 한국어로 답하라. 매뉴얼에 없으면 '매뉴얼에 없는 내용이라 고객센터로 문의해 주세요' 라고 답하라.

[매뉴얼]
{context}

[질문]
{question}"""


def _overlap(a, b):
    grams = lambda s: {s[i:i + 2] for i in range(len(s) - 1) if s[i:i + 2].strip()}
    return len(grams(a) & grams(b))


def generate(state: AgentState) -> AgentState:
    if DEMO:   # 🧪 LLM 대신 : 찾은 조각의 줄 가운데 질문과 글자가 가장 많이 겹치는 줄
        lines = [l.strip("- ").strip() for d in state["docs"] for l in d.splitlines() if l.strip().startswith("-")]
        best = max(lines, key=lambda l: _overlap(state["question"], l)) if lines else ""
        return {"answer": f"[연습 모드] 매뉴얼 안내 : {best}" if best else "매뉴얼에서 찾지 못했습니다."}
    from langchain_openai import ChatOpenAI
    llm = ChatOpenAI(model=CHAT_MODEL, temperature=0)
    msg = llm.invoke(PROMPT.format(context="\n\n".join(state["docs"]), question=state["question"]))
    return {"answer": msg.content}


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("retrieve", retrieve)
    g.add_node("generate", generate)
    g.add_edge(START, "retrieve")
    g.add_edge("retrieve", "generate")
    g.add_edge("generate", END)
    return g.compile()


graph = build_graph()


def ask(question: str) -> AgentState:
    return graph.invoke({"question": question})
