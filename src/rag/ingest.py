import os
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader

from src.rag.chunking import chunk_text
from src.rag.vectorstore import build_vectorstore

DOCS_DIR = Path("data/docs")


def load_raw_text(file_path: Path) -> str:
    """Load a single file's text depending on its type."""
    if file_path.suffix.lower() == ".pdf":
        pages = PyPDFLoader(str(file_path)).load()
        return "\n\n".join(p.page_content for p in pages)
    elif file_path.suffix.lower() in (".txt", ".md", ".html"):
        return TextLoader(str(file_path), encoding="utf-8").load()[0].page_content
    else:
        return ""


def ingest_all_docs():
    all_chunks = []

    for file_path in DOCS_DIR.rglob("*"):
        if not file_path.is_file() or file_path.suffix.lower() not in (".pdf", ".txt", ".md", ".html"):
            continue

        print(f"Ingesting: {file_path}")
        text = load_raw_text(file_path)
        if not text.strip():
            continue

        doc_chunks = chunk_text(text, source=str(file_path.relative_to(DOCS_DIR)))
        all_chunks.extend(doc_chunks)

    print(f"Total chunks created: {len(all_chunks)}")
    build_vectorstore(all_chunks)
    print("Vectorstore built and persisted.")


if __name__ == "__main__":
    ingest_all_docs()