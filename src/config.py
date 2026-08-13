import os

# Which model to use: "qwen3" or "llama"
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "qwen3")

# Ollama model tags — adjust to whichever exact tag you've pulled locally
OLLAMA_MODEL_MAP = {
    "qwen3": "qwen3:8b",
    "llama": "llama3.1:8b",
}

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

VECTORSTORE_DIR = "data/vectorstore"
BENCHMARK_DATA_PATH = "data/benchmarks/benchmark_data.json"
NSIGHT_REPORTS_DIR = "data/nsight_reports"

AGENT_TEMPERATURE = 0.1  # low temperature — this is a technical diagnosis tool, not a creative one