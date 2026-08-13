from langchain_ollama import ChatOllama
from src.config import MODEL_PROVIDER, OLLAMA_MODEL_MAP, OLLAMA_BASE_URL, AGENT_TEMPERATURE


def get_llm(provider: str = None):
    """
    Returns a chat model instance for the given provider ('qwen3' or 'llama').
    Defaults to whatever MODEL_PROVIDER is set to in config.py / the MODEL_PROVIDER env var.
    This is the one function every other file should call — never instantiate
    ChatOllama directly elsewhere, so swapping models stays a one-line config change.
    """
    provider = provider or MODEL_PROVIDER

    if provider not in OLLAMA_MODEL_MAP:
        raise ValueError(f"Unknown model provider '{provider}'. Choose from: {list(OLLAMA_MODEL_MAP.keys())}")

    return ChatOllama(
        model=OLLAMA_MODEL_MAP[provider],
        base_url=OLLAMA_BASE_URL,
        temperature=AGENT_TEMPERATURE,
    )