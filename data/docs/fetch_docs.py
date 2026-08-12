import urllib.request
import os

DOCS = {
    "cuda_guide/CUDA_C_Programming_Guide.pdf":
        "https://docs.nvidia.com/cuda/pdf/CUDA_C_Programming_Guide.pdf",
    # Nsight Systems and Nsight Compute are primarily HTML docs, not single PDFs —
    # point these at the doc portal pages, or swap in specific PDF URLs if you find them
    "nsight_systems/README.txt":
        "https://docs.nvidia.com/nsight-systems/",
    "nsight_compute/README.txt":
        "https://docs.nvidia.com/nsight-compute/",
}

BASE_DIR = os.path.dirname(__file__)

def fetch():
    for relative_path, url in DOCS.items():
        dest = os.path.join(BASE_DIR, relative_path)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        print(f"Downloading {url} -> {dest}")
        urllib.request.urlretrieve(url, dest)

if __name__ == "__main__":
    fetch()