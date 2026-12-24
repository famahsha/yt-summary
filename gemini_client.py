"""Connect to Gemini and ask questions (with retry + backup model)."""
import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=180000),   # CHANGE 1: wait up to 3 minutes
)
MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash"]   # main model, then backup
LANG_NAMES = {"en": "English", "ar": "Arabic"}

# Token counter + prices (USD per 1 million tokens).
# ASSUMPTION: example prices for the PoC. Check Google's pricing page before relying on them.
USAGE = {"input_tokens": 0, "output_tokens": 0}
INPUT_PRICE_PER_1M = 0.30    # $0.30 for every 1,000,000 input tokens
OUTPUT_PRICE_PER_1M = 2.50   # $2.50 for every 1,000,000 output tokens


def estimated_cost():
    """Cost in USD of all Gemini calls in this run."""
    return (USAGE["input_tokens"] / 1_000_000 * INPUT_PRICE_PER_1M
            + USAGE["output_tokens"] / 1_000_000 * OUTPUT_PRICE_PER_1M)


def ask_gemini(contents):                            # CHANGE 2: "prompt" -> "contents"
    """Ask Gemini (text, or text + video). If busy, retry, then try the backup model."""
    for model in MODELS:
        for attempt in range(1, 4):
            try:
                print(f"  Using {model} (try {attempt}/3)...")
                response = client.models.generate_content(model=model, contents=contents)
                usage = response.usage_metadata                       # Gemini reports tokens used
                if usage:
                    USAGE["input_tokens"] += usage.prompt_token_count or 0
                    USAGE["output_tokens"] += usage.candidates_token_count or 0
                return response.text
            except Exception as e:
                wait = attempt * 5
                print(f"  {model} failed ({type(e).__name__}). Waiting {wait}s...")
                time.sleep(wait)
    raise Exception("Gemini is not available right now. Please try again later.")