import json
from langchain.tools import tool

# Rough diagnostic thresholds — tune these against your own profiling runs
OCCUPANCY_LOW_THRESHOLD = 40.0       # % — below this, occupancy is likely limiting throughput
MEMORY_BOUND_THRESHOLD = 70.0        # % — memory throughput above this vs compute suggests memory-bound
COMPUTE_BOUND_THRESHOLD = 70.0


def classify_kernel(metrics: dict) -> str:
    """
    Given one kernel's metrics (from Nsight Compute), classify the bottleneck type.
    Expects keys like 'sm__throughput...' and 'gpu__compute_memory_throughput...'
    — adjust key names to match your actual ncu CSV column headers.
    """
    compute_pct = float(metrics.get("sm__throughput.avg.pct_of_peak_sustained_elapsed", 0) or 0)
    memory_pct = float(metrics.get("gpu__compute_memory_throughput.avg.pct_of_peak_sustained_elapsed", 0) or 0)
    occupancy_pct = float(metrics.get("sm__warps_active.avg.pct_of_peak_sustained_active", 0) or 0)

    if occupancy_pct < OCCUPANCY_LOW_THRESHOLD:
        return f"low_occupancy (achieved {occupancy_pct:.1f}%, target >{OCCUPANCY_LOW_THRESHOLD}%)"
    if memory_pct > MEMORY_BOUND_THRESHOLD and memory_pct > compute_pct:
        return f"memory_bound (memory throughput {memory_pct:.1f}% vs compute {compute_pct:.1f}%)"
    if compute_pct > COMPUTE_BOUND_THRESHOLD and compute_pct > memory_pct:
        return f"compute_bound (compute throughput {compute_pct:.1f}% vs memory {memory_pct:.1f}%)"
    return f"balanced (compute {compute_pct:.1f}%, memory {memory_pct:.1f}%, occupancy {occupancy_pct:.1f}%)"


def find_top_time_consumers(gpu_trace: list[dict], top_n: int = 5) -> list[dict]:
    """Sort GPU trace events by duration to find what's eating the most time."""
    duration_key = next((k for k in (gpu_trace[0].keys() if gpu_trace else [])
                          if "dur" in k.lower()), None)
    if not duration_key:
        return []
    sorted_events = sorted(gpu_trace, key=lambda e: float(e.get(duration_key, 0) or 0), reverse=True)
    return sorted_events[:top_n]


@tool
def diagnose_bottleneck(profile_json: str) -> str:
    """
    Takes the JSON output from profile_gpu_code and produces a structured diagnosis:
    top time-consuming operations, and (if kernel_metrics present) whether kernels
    are memory-bound, compute-bound, or occupancy-limited. This is what the agent
    hands to the LLM to explain in plain language.
    """
    data = json.loads(profile_json)
    gpu_trace = data.get("gpu_trace_summary", [])
    kernel_metrics = data.get("kernel_metrics", [])

    diagnosis = {
        "top_time_consumers": find_top_time_consumers(gpu_trace),
        "kernel_classifications": [],
    }

    for kernel in kernel_metrics:
        diagnosis["kernel_classifications"].append({
            "kernel_name": kernel.get("Kernel Name", "unknown"),
            "classification": classify_kernel(kernel),
        })

    return json.dumps(diagnosis, indent=2)
