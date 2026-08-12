import re
from langchain_text_splitters import RecursiveCharacterTextSplitter

CODE_BLOCK_PATTERN = re.compile(r"```.*?```", re.DOTALL)


def extract_code_blocks(text: str):
    """Pull out fenced code blocks so they aren't split mid-example."""
    return CODE_BLOCK_PATTERN.findall(text)


def chunk_text(text: str, source: str, chunk_size: int = 800, chunk_overlap: int = 100):
    """
    Chunk a document's text while keeping code blocks atomic.
    Returns a list of dicts: {"content": str, "metadata": {...}}
    """
    code_blocks = extract_code_blocks(text)

    # Replace code blocks with placeholders so the splitter treats them as one unit
    placeholder_text = text
    for i, block in enumerate(code_blocks):
        placeholder_text = placeholder_text.replace(block, f"__CODE_BLOCK_{i}__", 1)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " "],
    )
    raw_chunks = splitter.split_text(placeholder_text)

    chunks = []
    for idx, chunk in enumerate(raw_chunks):
        # Restore any code blocks that landed in this chunk
        for i, block in enumerate(code_blocks):
            chunk = chunk.replace(f"__CODE_BLOCK_{i}__", block)

        chunks.append({
            "content": chunk,
            "metadata": {
                "source": source,
                "chunk_index": idx,
                "has_code": "__CODE_BLOCK_" in chunk or "```" in chunk,
            },
        })
    return chunks