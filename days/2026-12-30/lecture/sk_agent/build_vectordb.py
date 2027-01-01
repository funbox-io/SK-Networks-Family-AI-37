"""data/manual.txt → 조각(chunk) 나누기 → 임베딩 → chroma_db/ 에 저장 (한 번만 실행)"""
import shutil

from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from chatbot.agent import BASE_DIR, CHROMA_DIR, COLLECTION, DEMO, get_vectorstore

MANUAL = BASE_DIR / "data" / "manual.txt"


def main():
    text = MANUAL.read_text(encoding="utf-8")
    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=0,      # 단락(\n\n) 하나가 한 조각이 되도록
                                              separators=["\n\n", "\n", " ", ""])
    chunks = splitter.split_text(text)
    if CHROMA_DIR.exists():                       # 다시 만들 때 예전 조각이 섞이지 않게
        shutil.rmtree(CHROMA_DIR)
    get_vectorstore.cache_clear()
    db: Chroma = get_vectorstore()
    db.add_texts(chunks, metadatas=[{"source": "manual.txt", "chunk": i} for i in range(len(chunks))],
                 ids=[f"manual-{i}" for i in range(len(chunks))])
    print(f"임베딩 : {'🧪 해싱(연습 모드)' if DEMO else 'OpenAI'} · 조각 {len(chunks)}개 → {CHROMA_DIR.name}/ (저장된 수 {db._collection.count()})")


if __name__ == "__main__":
    main()
