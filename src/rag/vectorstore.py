from pathlib import Path
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

PERSIST_DIR = "data/vectorstore"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

_embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def build_vectorstore(chunks: list[dict]):
    """Embed and persist chunks. chunks = [{"content": str, "metadata": dict}, ...]"""
    texts = [c["content"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]

    Path(PERSIST_DIR).mkdir(parents=True, exist_ok=True)

    db = Chroma.from_texts(
        texts=texts,
        embedding=_embeddings,
        metadatas=metadatas,
        persist_directory=PERSIST_DIR,
    )
    db.persist()
    return db


def get_vectorstore():
    """Load the existing persisted vectorstore for querying."""
    return Chroma(persist_directory=PERSIST_DIR, embedding_function=_embeddings)


def similarity_search(query: str, k: int = 4):
    """Convenience function used by the retriever tool."""
    db = get_vectorstore()
    return db.similarity_search(query, k=k)