import ollama
import time
from dataclasses import dataclass


@dataclass
class LLMResult:
    text: str
    ttft: float
    total_latency: float
    token_count: int
    tokens_per_sec: float


def generate(model: str, prompt: str, temperature: float = 0.0) -> LLMResult:
    start = time.perf_counter()
    first_token_time = None
    full_text = ""
    final_chunk = None

    stream = ollama.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": temperature},
        stream=True,
    )

    for chunk in stream:
        if first_token_time is None:
            first_token_time = time.perf_counter()
        full_text += chunk["message"]["content"]
        if chunk.get("done"):
            final_chunk = chunk

    end = time.perf_counter()
    ttft = first_token_time - start if first_token_time else 0
    total_latency = end - start

    if final_chunk is not None:
        token_count = final_chunk.get("eval_count", 0)
        eval_duration_sec = final_chunk.get("eval_duration", 0) / 1e9
        tokens_per_sec = token_count / eval_duration_sec if eval_duration_sec > 0 else 0
    else:
        token_count = 0
        tokens_per_sec = 0

    return LLMResult(full_text, ttft, total_latency, token_count, tokens_per_sec)