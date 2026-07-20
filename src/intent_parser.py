import json
from pydantic import ValidationError
from llm_client import generate
from schemas import IntentResponse
from intents import INTENT_SCHEMA

MAX_RETRIES = 3


def _build_system_prompt() -> str:
    intent_lines = []
    for intent, fields in INTENT_SCHEMA.items():
        if fields:
            field_desc = ", ".join(f'"{k}": {v}' for k, v in fields.items())
            intent_lines.append(f'- "{intent}": entities = {{{field_desc}}}')
        else:
            intent_lines.append(f'- "{intent}": entities = {{}} (no extra fields needed)')

    intents_block = "\n".join(intent_lines)

    return f"""You are an intent classifier. Given a user request, respond with ONLY a JSON object matching this schema:

{{
  "intent": one of the intents listed below,
  "action": "short description of what to do",
  "confidence": float between 0.0 and 1.0,
  "entities": {{}} (use the EXACT field names shown for the chosen intent)
}}

Valid intents and their required entity field names:
{intents_block}

Use the entity field names EXACTLY as shown above — do not invent alternate names.
Return ONLY the JSON. No markdown fences, no explanation, no extra text.
"""


SYSTEM_PROMPT = _build_system_prompt()


def parse_intent(user_request: str, model: str = "llama3.2:latest") -> IntentResponse:
    prompt = f"{SYSTEM_PROMPT}\n\nUser request: {user_request}"
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        result = generate(model, prompt, temperature=0.0)
        raw_text = result.text.strip()

        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            if raw_text.startswith("json"):
                raw_text = raw_text[4:].strip()

        try:
            parsed_dict = json.loads(raw_text)
            validated = IntentResponse(**parsed_dict)
            return validated

        except (json.JSONDecodeError, ValidationError) as e:
            last_error = e
            print(f"[Attempt {attempt}/{MAX_RETRIES}] Validation failed: {e}")
            prompt = (
                f"{SYSTEM_PROMPT}\n\n"
                f"User request: {user_request}\n\n"
                f"Your previous response was invalid: {raw_text}\n"
                f"Error: {str(e)}\n"
                f"Fix the response and return ONLY valid JSON matching the schema."
            )

    raise RuntimeError(f"Failed to get valid structured output after {MAX_RETRIES} attempts. Last error: {last_error}")