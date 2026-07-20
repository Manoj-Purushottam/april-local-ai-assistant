import csv
import os
from datetime import datetime

from intent_parser import parse_intent, MAX_RETRIES
from llm_client import generate
from schemas import IntentResponse
from pydantic import ValidationError
import json

TEST_PROMPTS = [
    "Can you find my resume file?",
    "Read the contents of notes.txt",
    "Summarize the PDF in my downloads folder",
    "What is 245 times 17?",
    "How's the weather today?",
    "Rename budget.xlsx to budget_final.xlsx",
    "Add 10 and 32, then tell me a joke",
    "Open my project report",
]

TEMPERATURES = [0.0, 0.7]
MODEL = "llama3.2:latest"


def single_attempt_valid(user_request: str, temperature: float) -> tuple[bool, str]:
    """
    Tests ONE generation attempt (no retry loop) against the schema.
    Returns (is_valid, raw_text). We bypass parse_intent()'s retry logic here
    on purpose — the study measures first-attempt validity, not
    validity-after-retries, since retries would mask the temperature effect.
    """
    from intent_parser import SYSTEM_PROMPT
    prompt = f"{SYSTEM_PROMPT}\n\nUser request: {user_request}"
    result = generate(MODEL, prompt, temperature=temperature)
    raw_text = result.text.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:].strip()

    try:
        parsed = json.loads(raw_text)
        IntentResponse(**parsed)
        return True, raw_text
    except (json.JSONDecodeError, ValidationError):
        return False, raw_text


def run_temperature_study(output_path="reports/temperature_study.csv"):
    rows = []

    for temperature in TEMPERATURES:
        valid_count = 0
        for prompt in TEST_PROMPTS:
            is_valid, raw_text = single_attempt_valid(prompt, temperature)
            valid_count += int(is_valid)

            rows.append({
                "temperature": temperature,
                "prompt": prompt[:40],
                "valid_json": is_valid,
                "raw_output": raw_text[:100],
            })
            print(f"[temp={temperature}] valid={is_valid} | {prompt[:40]}")

        validity_rate = valid_count / len(TEST_PROMPTS) * 100
        print(f"\n>>> temperature={temperature}: {valid_count}/{len(TEST_PROMPTS)} valid ({validity_rate:.0f}%)\n")

    os.makedirs("reports", exist_ok=True)
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved results to {output_path}")


if __name__ == "__main__":
    run_temperature_study()