import json
from pydantic import ValidationError
from llm_client import generate
from schemas import IntentResponse

MAX_RETRIES = 3

SYSTEM_PROMPT = """You are an intent classifier. Given a user request, respond with ONLY a JSON object matching this exact schema:

{
  "intent": one of ["search_file", "read_file", "summarize_pdf", "calculate", "chat","send_email"],
  "action": "short description of what to do",
  "confidence": float between 0.0 and 1.0,
  "entities": {} (any relevant extracted values, e.g. filename)
}

Return ONLY the JSON. No markdown fences, no explanation, no extra text.
"""


def parse_intent(user_request: str, model: str = "llama3.2:latest") -> IntentResponse:
    prompt = f"{SYSTEM_PROMPT}\n\nUser request: {user_request}"
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        result = generate(model, prompt, temperature=0.0)
        raw_text = result.text.strip()

        # Models often wrap JSON in ```json fences despite instructions — strip defensively
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            if raw_text.startswith("json"):
                raw_text = raw_text[4:].strip()

        try:
            parsed_dict = json.loads(raw_text)
            validated = IntentResponse(**parsed_dict)
            return validated  # success — exit immediately

        except (json.JSONDecodeError, ValidationError) as e:
            last_error = e
            print(f"[Attempt {attempt}/{MAX_RETRIES}] Validation failed: {e}")

            # Feed the actual error back to the model — this is the key retry mechanic
            prompt = (
                f"{SYSTEM_PROMPT}\n\n"
                f"User request: {user_request}\n\n"
                f"Your previous response was invalid: {raw_text}\n"
                f"Error: {str(e)}\n"
                f"Fix the response and return ONLY valid JSON matching the schema."
            )

    raise RuntimeError(
        f"Failed to get valid structured output after {MAX_RETRIES} attempts. "
        f"Last error: {last_error}"
    )