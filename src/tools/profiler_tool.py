import subprocess
import os
import json
import pandas as pd
from pathlib import Path
from langchain.tools import tool

REPORTS_DIR = Path("data/nsight_reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def run_nsys_profile(script_path: str, run_label: str) -> dict:
    """
    Runs Nsight Systems on the target script, exports a CSV summary.
    Returns paths to the generated report files.
    """
    report_prefix = REPORTS_DIR / run_label
    nsys_rep = f"{report_prefix}.nsys-rep"

    # Profile the script
    subprocess.run(
        ["nsys", "profile", "-o", str(report_prefix), "--force-overwrite", "true",
         "python", script_path],
        check=True,
        capture_output=True,
        text=True,
    )

    # Export CPU/GPU summary stats as CSV — report names depend on your Nsight version;
    # run `nsys stats --help` locally to confirm available report types
    csv_output = f"{report_prefix}_gputrace.csv"
    subprocess.run(
        ["nsys", "stats", "--report", "cuda_gpu_trace", "--format", "csv",
         "--output", str(report_prefix), nsys_rep],
        check=True,
        capture_output=True,
        text=True,
    )

    return {"nsys_rep": nsys_rep, "csv": csv_output}


def run_ncu_profile(script_path: str, run_label: str) -> dict:
    """
    Runs Nsight Compute for kernel-level metrics: occupancy, memory throughput,
    compute throughput. Slower than nsys, so only run on the hot kernels.
    """
    report_prefix = REPORTS_DIR / f"{run_label}_ncu"
    csv_output = f"{report_prefix}.csv"

    subprocess.run(
        ["ncu", "--csv", "--log-file", str(csv_output),
         "--metrics",
         "sm__throughput.avg.pct_of_peak_sustained_elapsed,"
         "gpu__compute_memory_throughput.avg.pct_of_peak_sustained_elapsed,"
         "sm__warps_active.avg.pct_of_peak_sustained_active",
         "python", script_path],
        check=True,
        capture_output=True,
        text=True,
    )

    return {"csv": csv_output}


def parse_nsys_csv(csv_path: str) -> list[dict]:
    if not os.path.exists(csv_path):
        return []
    df = pd.read_csv(csv_path)
    return df.to_dict(orient="records")


def parse_ncu_csv(csv_path: str) -> list[dict]:
    if not os.path.exists(csv_path):
        return []
    df = pd.read_csv(csv_path)
    return df.to_dict(orient="records")


@tool
def profile_gpu_code(script_path: str, run_label: str = "run", deep_profile: bool = False) -> str:
    """
    Profiles a Python/PyTorch script's GPU execution using NVIDIA Nsight Systems,
    and optionally Nsight Compute for kernel-level detail.
    Returns a JSON string summarizing kernel times, memory transfers, and (if deep_profile)
    occupancy/throughput metrics — used to diagnose GPU performance bottlenecks.
    """
    nsys_result = run_nsys_profile(script_path, run_label)
    gpu_trace = parse_nsys_csv(nsys_result["csv"])

    result = {
        "script": script_path,
        "gpu_trace_summary": gpu_trace[:20],  # cap size for LLM context
        "total_events": len(gpu_trace),
    }

    if deep_profile:
        ncu_result = run_ncu_profile(script_path, run_label)
        result["kernel_metrics"] = parse_ncu_csv(ncu_result["csv"])

    return json.dumps(result)