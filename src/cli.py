import argparse
from llm_client import generate

def main():
    parser = argparse.ArgumentParser(description="Offline Local AI Assistant")
    parser.add_argument("prompt", type=str, help="Prompt to send to the model")
    parser.add_argument("--model", default="gemma3:4b")
    parser.add_argument("--temperature", type=float, default=0.0)
    args = parser.parse_args()

    result = generate(args.model, args.prompt, args.temperature)
    print(f"\n{result.text}\n")
    print(f"[TTFT: {result.ttft:.2f}s | Total: {result.total_latency:.2f}s | TPS: {result.tokens_per_sec:.1f}]")

if __name__ == "__main__":
    main()