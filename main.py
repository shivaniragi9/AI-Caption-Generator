"""AI Social Media Caption Generator.

A beginner-friendly terminal application that uses the Google Gemini API
(via the official `google-genai` SDK) to generate 3 unique Instagram captions
in a chosen writing tone: casual, funny, or professional.
"""

import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors

# httpx2 is installed automatically with `google-genai` v3+, so we use it when
# available to give clearer messages for network/connection errors.
try:
    import httpx2
except ImportError:  # pragma: no cover - fallback if transport library changes
    httpx2 = None

try:
    import requests
except ImportError:  # pragma: no cover - optional fallback
    requests = None

# Load environment variables from the `.env` file in this project folder.
# Existing system environment variables are not overwritten.
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

# Placeholder value shipped in `.env` and `.env.example`.
PLACEHOLDER_API_KEY = "your_api_key_here"

# Current stable Gemini Flash model recommended for fast text generation.
MODEL_NAME = "gemini-3.8-flash"

# Retry settings for temporary Gemini HTTP 503 (Service Unavailable) errors.
MAX_ATTEMPTS = 3
RETRY_DELAYS = (2, 4)  # Seconds to wait before attempt 2 and attempt 3.

# Supported writing tones mapped to brief style descriptions for the prompt.
TONE_GUIDELINES = {
    "casual": "friendly, warm, relaxed, and relatable, like talking to a friend",
    "funny": "playful, witty, lighthearted, and humorous without being offensive",
    "professional": "polished, clear, confident, and suitable for a brand or career profile",
}


class CaptionGeneratorError(Exception):
    """Custom exception carrying a clean, user-friendly error message."""


def _load_api_key() -> str:
    """Read and validate the Gemini API key without ever exposing its value."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == PLACEHOLDER_API_KEY:
        raise CaptionGeneratorError(
            "GEMINI_API_KEY is missing or still set to the placeholder value.\n"
            "Open the .env file and replace 'your_api_key_here' with your real "
            "key from Google AI Studio (https://aistudio.google.com/)."
        )
    return api_key


def _initialize_client() -> genai.Client | None:
    """Initialize the Gemini client if a valid-looking API key is available."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == PLACEHOLDER_API_KEY:
        return None
    return genai.Client(api_key=api_key)


# Read the API key from the environment and initialize the Gemini client.
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
client = _initialize_client()


def _format_api_error(error: errors.APIError) -> str:
    """Convert a Gemini API error into a clear, beginner-friendly message."""
    code = getattr(error, "code", None)
    status = str(getattr(error, "status", "") or "").upper()
    message = str(getattr(error, "message", "") or "").lower()

    # Check for rate-limit or quota exhaustion (HTTP 429).
    if code == 429 or status == "RESOURCE_EXHAUSTED" or "quota" in message or "rate limit" in message:
        return (
            "API quota or rate limit reached (HTTP 429). "
            "Please wait a moment and try again, or check your usage in Google AI Studio."
        )

    # Check for invalid or unauthorized API key errors.
    if (
        code in (401, 403)
        or status in ("UNAUTHENTICATED", "PERMISSION_DENIED")
        or "api key" in message
        or "api_key_invalid" in message
        or "invalid key" in message
    ):
        return (
            "Invalid or unauthorized API key. "
            "Please double-check GEMINI_API_KEY in your .env file and ensure the key is active."
        )

    # Check for temporary server overload (HTTP 503).
    if _is_service_unavailable_error(error):
        return (
            "Google Gemini is temporarily busy or unavailable (HTTP 503). "
            "Please wait a moment and try again."
        )

    # Check for temporary server-side errors (HTTP 5xx).
    if isinstance(error, errors.ServerError) or (isinstance(code, int) and code >= 500):
        return (
            f"Google Gemini is experiencing a temporary server issue (HTTP {code}). "
            "Please try again in a few seconds."
        )

    # Fallback message for any other client or API error.
    detail = getattr(error, "message", None) or str(error)
    return f"Gemini API error (HTTP {code}): {detail}"


def _is_service_unavailable_error(error: errors.APIError) -> bool:
    """Return True if the Gemini API error represents HTTP 503 (UNAVAILABLE)."""
    code = getattr(error, "code", None)
    status = str(getattr(error, "status", "") or "").upper()
    return code == 503 or status == "UNAVAILABLE"


def _is_network_error(error: Exception) -> bool:
    """Return True if the exception represents a network or timeout failure."""
    if isinstance(error, (ConnectionError, TimeoutError, OSError)):
        return True
    if httpx2 is not None and isinstance(error, httpx2.RequestError):
        return True
    if requests is not None and isinstance(error, requests.exceptions.RequestException):
        return True
    return False


def generate_caption(topic: str, tone: str = "casual") -> str:
    """Generate 3 unique Instagram captions for a given topic and tone.

    Args:
        topic: The subject or theme of the Instagram post.
        tone: Writing style ('casual', 'funny', or 'professional').

    Returns:
        A formatted string containing 3 unique Instagram captions.

    Raises:
        ValueError: If the topic is empty or the tone is unsupported.
        CaptionGeneratorError: If the API key is missing/invalid, a network
            failure occurs, quota limits are hit, or the API returns an error.
    """
    cleaned_topic = topic.strip() if isinstance(topic, str) else ""
    if not cleaned_topic:
        raise ValueError("Topic cannot be empty. Please enter a topic for your caption.")

    cleaned_tone = tone.strip().lower() if isinstance(tone, str) else ""
    if cleaned_tone not in TONE_GUIDELINES:
        valid_tones = ", ".join(TONE_GUIDELINES.keys())
        raise ValueError(f"Unsupported tone '{tone}'. Please choose one of: {valid_tones}.")

    # Ensure the API key is configured and the Gemini client is initialized.
    _load_api_key()
    active_client = client
    if active_client is None:
        raise CaptionGeneratorError(
            "Gemini client is not initialized. Please configure GEMINI_API_KEY in .env."
        )

    # Build a clear prompt instructing Gemini to return exactly 3 captions.
    tone_description = TONE_GUIDELINES[cleaned_tone]
    prompt = (
        f"Write exactly 3 unique Instagram captions about the following topic:\n"
        f"Topic: {cleaned_topic}\n"
        f"Tone: {cleaned_tone} ({tone_description})\n\n"
        "Requirements:\n"
        "- Return exactly 3 different captions numbered 1., 2., and 3.\n"
        "- Make each caption distinct in angle and phrasing.\n"
        "- Keep each caption concise, engaging, and ready to post on Instagram.\n"
        "- Include 1-3 fitting emojis and 2-4 relevant hashtags per caption.\n"
        "- Do not include any introductory or closing text outside the 3 numbered captions."
    )

    # Call Gemini with automatic retries for temporary HTTP 503 errors.
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = active_client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
            )
            break
        except errors.APIError as error:
            if _is_service_unavailable_error(error):
                if attempt < MAX_ATTEMPTS:
                    wait_seconds = RETRY_DELAYS[attempt - 1]
                    print(
                        f"Gemini is temporarily unavailable (HTTP 503). "
                        f"Retrying in {wait_seconds} seconds "
                        f"(attempt {attempt + 1} of {MAX_ATTEMPTS})..."
                    )
                    time.sleep(wait_seconds)
                    continue
                raise CaptionGeneratorError(
                    "Google Gemini is currently busy or unavailable (HTTP 503) "
                    f"after {MAX_ATTEMPTS} attempts. Please try again in a minute."
                ) from error
            raise CaptionGeneratorError(_format_api_error(error)) from error
        except Exception as error:
            if _is_network_error(error):
                raise CaptionGeneratorError(
                    "Network error: Could not connect to the Gemini API. "
                    "Please check your internet connection and try again."
                ) from error
            raise CaptionGeneratorError(
                f"Unexpected error while generating captions: {error}"
            ) from error

    captions_text = (response.text or "").strip()
    if not captions_text:
        raise CaptionGeneratorError(
            "The Gemini API returned an empty response. Please try again with a different topic."
        )

    return captions_text


def _prompt_for_tone() -> str | None:
    """Prompt the user to select a valid tone, or return None to quit."""
    valid_tones = list(TONE_GUIDELINES.keys())
    tone_options = " / ".join(valid_tones)

    while True:
        raw_tone = input(
            f"Choose a tone ({tone_options}) [default: casual]: "
        ).strip().lower()

        if raw_tone == "quit":
            return None

        if raw_tone == "":
            return "casual"

        if raw_tone in TONE_GUIDELINES:
            return raw_tone

        print(f"Invalid tone '{raw_tone}'. Please enter one of: {tone_options}.\n")


def main() -> int:
    """Run the interactive terminal loop for the caption generator."""
    print("=" * 55)
    print("   AI Social Media Caption Generator (Gemini AI)")
    print("=" * 55)
    print("Available tones: casual, funny, professional")
    print("Type 'quit' at any prompt to exit.\n")

    # Verify that the API key is configured before starting the prompt loop.
    try:
        _load_api_key()
    except CaptionGeneratorError as error:
        print(f"Configuration Error: {error}")
        return 1

    try:
        while True:
            topic = input("Enter a topic (or type quit to exit): ").strip()

            if topic.lower() == "quit":
                print("\nThank you for using AI Caption Generator!")
                break

            if not topic:
                print("Topic cannot be empty. Please enter a topic (or type quit to exit).\n")
                continue

            tone = _prompt_for_tone()
            if tone is None:
                print("\nThank you for using AI Caption Generator!")
                break

            print(f"\nGenerating 3 {tone} captions for '{topic}'...\n")

            try:
                captions = generate_caption(topic, tone=tone)
            except (ValueError, CaptionGeneratorError) as error:
                print(f"Error: {error}\n")
                continue

            print("-" * 55)
            print(f"Topic: {topic} | Tone: {tone.capitalize()}")
            print("-" * 55)
            print(captions)
            print("-" * 55 + "\n")

    except (KeyboardInterrupt, EOFError):
        print("\n\nThank you for using AI Caption Generator!")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

