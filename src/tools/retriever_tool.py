from langchain.tools import tool
from src.rag.vectorstore import similarity_search


@tool
def retrieve_documentation(query: str, k: int = 4) -> str:
    """
    Searches CUDA Programming Guide, Nsight Systems, and Nsight Compute documentation
    for content relevant to the query. Use this for conceptual questions
    (e.g., 'what does occupancy mean', 'how does memory coalescing work'),
    NOT for diagnosing a specific user's profiled code — use diagnose_bottleneck for that.
    """
    results = similarity_search(query, k=k)

    if not results:
        return "No relevant documentation found."

    formatted = []
    for i, doc in enumerate(results):
        source = doc.metadata.get("source", "unknown")
        formatted.append(f"[Source {i+1}: {source}]\n{doc.page_content}")

    return "\n\n---\n\n".join(formatted)