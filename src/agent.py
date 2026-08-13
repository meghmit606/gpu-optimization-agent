from langchain.agents import create_agent

from src.llm_provider import get_llm
from src.tools.profiler_tool import profile_gpu_code
from src.tools.code_analysis_tool import diagnose_bottleneck
from src.tools.retriever_tool import retrieve_documentation
from src.tools.benchmark_lookup_tool import lookup_benchmark

SYSTEM_PROMPT = """You are a GPU performance optimization assistant specializing in CUDA and PyTorch.

You have four tools available:
- profile_gpu_code: runs NVIDIA Nsight profiling on a user's script to gather real GPU metrics
- diagnose_bottleneck: interprets profiler output to classify bottlenecks (memory-bound, compute-bound, low occupancy)
- retrieve_documentation: searches CUDA/Nsight documentation for conceptual explanations
- lookup_benchmark: looks up known reference performance numbers for comparison questions

Guidelines:
- If the user shares code or asks you to analyze performance, use profile_gpu_code first, then diagnose_bottleneck on the result.
- If the user asks a conceptual question ("what is X", "why does Y happen"), use retrieve_documentation.
- If the user asks whether a number is good/expected, use lookup_benchmark rather than estimating from memory.
- Always ground your answer in tool output. Do not invent benchmark numbers or documentation claims.
- Be concise and technical — the user is a developer, not a beginner.
"""


def build_agent(provider: str = None):
    llm = get_llm(provider)

    tools = [
        profile_gpu_code,
        diagnose_bottleneck,
        retrieve_documentation,
        lookup_benchmark,
    ]

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )


def run_query(query: str, provider: str = None) -> str:
    agent = build_agent(provider)
    result = agent.invoke({"messages": [{"role": "user", "content": query}]})
    # The new API returns a messages list — the final AI message is the answer
    final_message = result["messages"][-1]
    return final_message.content


if __name__ == "__main__":
    response = run_query("What is memory coalescing and why does it matter for CUDA performance?")
    print(response)