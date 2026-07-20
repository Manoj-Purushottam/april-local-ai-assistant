import argparse
from intent_parser import parse_intent
from tools.tool_manager import dispatch


def main():
    parser = argparse.ArgumentParser(description="Offline Local AI Assistant")
    parser.add_argument("prompt", type=str, help="Natural language request")
    parser.add_argument("--model", default="llama3.2:latest")
    parser.add_argument("--execute", action="store_true", help="Actually perform file operations (default: dry-run)")
    args = parser.parse_args()

    # Step 1: classify intent
    intent_response = parse_intent(args.prompt, model=args.model)
    print(f"\n[Intent] {intent_response.intent} (confidence={intent_response.confidence})")
    print(f"[Entities] {intent_response.entities}\n")

    # Step 2: dispatch to the matching tool
    result = dispatch(intent_response, execute=args.execute)

    # Step 3: show the result
    if result.success:
        print(f"[Result] {result.output}")
    else:
        print(f"[Error] {result.error}")


if __name__ == "__main__":
    main()