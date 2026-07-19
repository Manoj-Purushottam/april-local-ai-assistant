import csv
import os
import subprocess
from datetime import datetime

from llm_client import generate

PROMPTS = [
    "Summarize the water cycle in two sentences.",
    "Write a Python function to reverse a string.",
    "What are three benefits of exercise?",
]

MODELS = ["llama3.2:latest", "gemma3:4b", "phi4-mini:latest"]


def get_ollama_gpu_memory_mb():
    """
    Queries nvidia-smi for per-process GPU memory usage and returns
    the value for the Ollama process, in MB. Returns None if nvidia-smi
    isn't available or no Ollama-related process is currently on the GPU.
    """
    try:
        output = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-compute-apps=pid,process_name,used_memory",
                "--format=csv,noheader,nounits",
            ],
            encoding="utf-8",
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None

    for line in output.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 3:
            continue
        pid, name, used_mb = parts
        if "ollama" in name.lower():
            try:
                return float(used_mb)
            except ValueError:
                return None
    return None


def run_benchmark(output_path: str = "reports/benchmark_results.csv"):
    rows = []

    for model in MODELS:
        for prompt in PROMPTS:
            result = generate(model, prompt, temperature=0.0)
            gpu_mem_mb = get_ollama_gpu_memory_mb()

            rows.append({
                "timestamp": datetime.now().isoformat(),
                "model": model,
                "prompt": prompt[:40],
                "ttft_sec": round(result.ttft, 3),
                "total_latency_sec": round(result.total_latency, 3),
                "token_count": result.token_count,
                "tokens_per_sec": round(result.tokens_per_sec, 2),
                "gpu_mem_mb": round(gpu_mem_mb, 2) if gpu_mem_mb is not None else "N/A",
            })

            gpu_str = f"{gpu_mem_mb:.0f}MB" if gpu_mem_mb is not None else "N/A"
            print(
                f"{model:20s} | {prompt[:30]:30s}... | "
                f"TTFT={result.ttft:.2f}s TPS={result.tokens_per_sec:.1f} GPU={gpu_str}"
            )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} results to {output_path}")


if __name__ == "__main__":
    run_benchmark()