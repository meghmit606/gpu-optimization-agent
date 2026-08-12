import json
from pathlib import Path
from langchain.tools import tool

BENCHMARK_DATA_PATH = Path("data/benchmarks/benchmark_data.json")


def load_benchmark_data() -> dict:
    if not BENCHMARK_DATA_PATH.exists():
        return {}
    with open(BENCHMARK_DATA_PATH, "r") as f:
        return json.load(f)


@tool
def lookup_benchmark(operation: str, gpu_architecture: str = "", precision: str = "") -> str:
    """
    Looks up known reference performance numbers for a GPU operation
    (e.g., 'matmul', 'conv2d') at a given precision (e.g., 'fp16', 'int8')
    and GPU architecture (e.g., 'ampere', 'ada'). Use this for comparative
    questions like 'what throughput should I expect', instead of guessing a number.
    Returns the closest matching entries found.
    """
    data = load_benchmark_data()
    if not data:
        return "No benchmark data available."

    matches = []
    for entry in data.get("benchmarks", []):
        op_match = operation.lower() in entry.get("operation", "").lower()
        arch_match = (not gpu_architecture) or gpu_architecture.lower() in entry.get("gpu_architecture", "").lower()
        prec_match = (not precision) or precision.lower() in entry.get("precision", "").lower()

        if op_match and arch_match and prec_match:
            matches.append(entry)

    if not matches:
        return f"No benchmark data found for operation='{operation}', architecture='{gpu_architecture}', precision='{precision}'."

    return json.dumps(matches, indent=2)
