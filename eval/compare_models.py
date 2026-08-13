import json
from src.agent import run_query

TEST_QUERIES = [
    "What is memory coalescing and why does it matter?",
    "What throughput should I expect for fp16 matmul on Ampere?",
    # add your full 15-20 question set here
]

def compare_models(queries: list[str]):
    results = []
    for query in queries:
        print(f"\nQuery: {query}")

        qwen_response = run_query(query, provider="qwen3")
        print(f"  Qwen3: {qwen_response[:150]}...")

        llama_response = run_query(query, provider="llama")
        print(f"  Llama: {llama_response[:150]}...")

        results.append({
            "query": query,
            "qwen3_response": qwen_response,
            "llama_response": llama_response,
        })

    with open("eval/comparison_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\nSaved to eval/comparison_results.json")


if __name__ == "__main__":
    compare_models(TEST_QUERIES)
    