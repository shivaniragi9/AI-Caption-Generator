"""ContentForge — AI Social Media & Content Generator (Week 2).

Extends the Week 1 AI Caption Generator with:
- Reusable prompt templates and system prompt (`prompts.py`)
- Three content types: Instagram Caption, Tweet (few-shot), and Blog Outline
- Persistent generation history (`history.py` -> `history.json`)
- Regeneration with modified instructions (e.g., "Make it shorter.")

Preserves the existing Google Gemini API integration (`google-genai`),
API key security (`.env`), timeout, retry logic, and Week 1 tone controls.
"""

import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

import prompts
from history import ContentHistory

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

# Project paths anchored to this file so running from any folder works cleanly.
PROJECT_DIR = Path(__file__).resolve().parent
ENV_PATH = PROJECT_DIR / ".env"
HISTORY_PATH = PROJECT_DIR / "history.json"

# Load environment variables from `.env` without overwriting OS env vars.
load_dotenv(dotenv_path=ENV_PATH)

# Placeholder value shipped in `.env`.
PLACEHOLDER_API_KEY = "your_api_key_here"

# Use the same stable, fast Gemini model across all content types and tones.
MODEL_NAME = "gemini-3.5-flash-lite"

# Per-request timeout in milliseconds (15 seconds) to prevent indefinite hangs.
REQUEST_TIMEOUT_MS = 15000

# Retry settings for temporary Gemini server errors (e.g., HTTP 500, 502, 503, 504).
MAX_ATTEMPTS = 3
RETRY_DELAYS = (2, 4)  # Seconds to wait before attempt 2 and attempt 3.
RETRYABLE_STATUS_CODES = {500, 502, 503, 504}
RETRYABLE_STATUS_NAMES = {"UNAVAILABLE", "INTERNAL", "DEADLINE_EXCEEDED"}

# Re-export Week 1 tone definitions from `prompts.py` for compatibility.
TONE_MENU = prompts.TONE_MENU
TONE_VARIATIONS = prompts.TONE_VARIATIONS

# Human-readable labels for content types.
CONTENT_LABELS = {
    "caption": "Caption",
    "tweet": "Tweet",
    "blog_outline": "Blog Outline",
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
    # Disable hidden SDK retries (attempts=1) so our explicit retry loop
    # (2s, 4s) stays predictable and never appears to hang.
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=REQUEST_TIMEOUT_MS,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )


# Read the API key from the environment and initialize the Gemini client.
API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
client = _initialize_client()


def _format_api_error(error: errors.APIError) -> str:
    """Convert a Gemini API error into a clear, beginner-friendly message."""
    code = getattr(error, "code", None)
    status = str(getattr(error, "status", "") or "").upper()
    message = str(getattr(error, "message", "") or "").lower()

    if code == 429 or status == "RESOURCE_EXHAUSTED" or "quota" in message or "rate limit" in message:
        return (
            "API quota or rate limit reached (HTTP 429). "
            "Please wait a moment and try again, or check your usage in Google AI Studio."
        )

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

    if _is_service_unavailable_error(error):
        return (
            "Google Gemini is temporarily busy or unavailable (HTTP 503). "
            "This is a server-side capacity issue (not caused by your selected tone). "
            "Please wait a moment and try again."
        )

    if isinstance(error, errors.ServerError) or (isinstance(code, int) and code >= 500):
        return (
            f"Google Gemini is experiencing a temporary server issue (HTTP {code}). "
            "Please try again in a few seconds."
        )

    detail = getattr(error, "message", None) or str(error)
    return f"Gemini API error (HTTP {code}): {detail}"


def _is_service_unavailable_error(error: errors.APIError) -> bool:
    """Return True if the Gemini API error represents HTTP 503 (UNAVAILABLE)."""
    code = getattr(error, "code", None)
    status = str(getattr(error, "status", "") or "").upper()
    return code == 503 or status == "UNAVAILABLE"


def _is_temporary_server_error(error: errors.APIError) -> bool:
    """Return True if the Gemini API error is a transient 5xx server error."""
    code = getattr(error, "code", None)
    status = str(getattr(error, "status", "") or "").upper()
    return code in RETRYABLE_STATUS_CODES or status in RETRYABLE_STATUS_NAMES


def _is_timeout_error(error: Exception) -> bool:
    """Return True if the exception represents a request timeout."""
    if isinstance(error, TimeoutError):
        return True
    if httpx2 is not None and isinstance(error, httpx2.TimeoutException):
        return True
    if requests is not None and isinstance(error, requests.exceptions.Timeout):
        return True
    return False


def _is_network_error(error: Exception) -> bool:
    """Return True if the exception represents a network or timeout failure."""
    if isinstance(error, (ConnectionError, TimeoutError, OSError)):
        return True
    if httpx2 is not None and isinstance(error, httpx2.RequestError):
        return True
    if requests is not None and isinstance(error, requests.exceptions.RequestException):
        return True
    return False


def _extract_response_text(response: object) -> tuple[str, str]:
    """Safely extract generated text from a Gemini response object.

    Returns:
        A tuple of (text, reason_if_empty).
    """
    if response is None:
        return "", "No response object was returned by the Gemini API."

    try:
        raw_text = getattr(response, "text", None)
        if isinstance(raw_text, str) and raw_text.strip():
            return raw_text.strip(), ""
    except ValueError:
        pass

    candidates = getattr(response, "candidates", None) or []
    parts_text: list[str] = []
    finish_reasons: list[str] = []

    for candidate in candidates:
        finish_reason = getattr(candidate, "finish_reason", None)
        if finish_reason:
            finish_reasons.append(str(finish_reason))

        content = getattr(candidate, "content", None)
        parts = getattr(content, "parts", None) or []
        for part in parts:
            text_piece = getattr(part, "text", None)
            if isinstance(text_piece, str) and text_piece.strip():
                parts_text.append(text_piece.strip())

    if parts_text:
        return "\n".join(parts_text).strip(), ""

    prompt_feedback = getattr(response, "prompt_feedback", None)
    block_reason = getattr(prompt_feedback, "block_reason", None)
    if block_reason:
        return "", f"The request was blocked by Gemini safety filters ({block_reason})."
    if finish_reasons:
        return "", f"Gemini returned no text (finish reason: {', '.join(finish_reasons)})."
    return "", "Gemini returned an empty response with no generated text."


def _call_gemini(prompt: str) -> str:
    """Send a prompt to Gemini with the shared system prompt, timeout, and retries."""
    _load_api_key()
    active_client = client
    if active_client is None:
        raise CaptionGeneratorError(
            "Gemini client is not initialized. Please configure GEMINI_API_KEY in .env."
        )

    config = types.GenerateContentConfig(system_instruction=prompts.SYSTEM_PROMPT)
    response = None
    last_server_error: errors.APIError | None = None
    timeout_seconds = REQUEST_TIMEOUT_MS // 1000

    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(
            f"[DEBUG] Sending request to Gemini model '{MODEL_NAME}' "
            f"(attempt {attempt}/{MAX_ATTEMPTS}, timeout: {timeout_seconds}s)...",
            flush=True,
        )
        start_time = time.time()
        try:
            response = active_client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=config,
            )
            elapsed = time.time() - start_time
            print(
                f"[DEBUG] Response received from '{MODEL_NAME}' in {elapsed:.2f}s.",
                flush=True,
            )
            break
        except errors.APIError as error:
            elapsed = time.time() - start_time
            code = getattr(error, "code", None) or "unknown"
            status = getattr(error, "status", None) or "API_ERROR"
            print(
                f"[DEBUG] Attempt {attempt}/{MAX_ATTEMPTS} failed with "
                f"HTTP {code} ({status}) after {elapsed:.2f}s.",
                flush=True,
            )
            if _is_temporary_server_error(error):
                last_server_error = error
                if attempt < MAX_ATTEMPTS:
                    wait_seconds = RETRY_DELAYS[attempt - 1]
                    print(
                        f"Gemini is temporarily unavailable (HTTP {code}). "
                        f"Retrying in {wait_seconds} seconds "
                        f"(attempt {attempt + 1} of {MAX_ATTEMPTS})...",
                        flush=True,
                    )
                    time.sleep(wait_seconds)
                    continue
                break
            raise CaptionGeneratorError(_format_api_error(error)) from error
        except Exception as error:
            elapsed = time.time() - start_time
            print(
                f"[DEBUG] Attempt {attempt}/{MAX_ATTEMPTS} failed with "
                f"{type(error).__name__} after {elapsed:.2f}s.",
                flush=True,
            )
            if _is_timeout_error(error):
                raise CaptionGeneratorError(
                    f"Request timed out after {timeout_seconds} seconds while waiting "
                    f"for Gemini ('{MODEL_NAME}'). Please check your connection and try again."
                ) from error
            if _is_network_error(error):
                raise CaptionGeneratorError(
                    "Network error: Could not connect to the Gemini API. "
                    "Please check your internet connection and try again."
                ) from error
            raise CaptionGeneratorError(
                f"Unexpected error while generating content: {error}"
            ) from error

    if response is None and last_server_error is not None:
        code = getattr(last_server_error, "code", None) or "5xx"
        if _is_service_unavailable_error(last_server_error):
            raise CaptionGeneratorError(
                "Google Gemini is currently experiencing high demand or is "
                f"temporarily unavailable (HTTP 503) after {MAX_ATTEMPTS} attempts. "
                "This is a server-side issue, not caused by your selected tone or prompt. "
                "Please try again in a minute."
            ) from last_server_error
        raise CaptionGeneratorError(
            f"Google Gemini encountered a temporary server error (HTTP {code}) "
            f"after {MAX_ATTEMPTS} attempts. Please try again in a minute."
        ) from last_server_error

    output_text, empty_reason = _extract_response_text(response)
    if not output_text:
        raise CaptionGeneratorError(
            f"{empty_reason} Please try again or rephrase your topic."
        )

    print(
        f"[DEBUG] Extracted {len(output_text)} characters of generated text.",
        flush=True,
    )
    return output_text


def generate_caption(
    topic: str,
    tone: str = "casual",
    extra_instruction: str = "",
) -> str:
    """Generate 3 unique Instagram captions in a single selected tone."""
    prompt = prompts.caption(topic, tone=tone, extra_instruction=extra_instruction)
    return _call_gemini(prompt)


def generate_tweet(topic: str, extra_instruction: str = "") -> str:
    """Generate one ready-to-post tweet using few-shot prompt examples."""
    prompt = prompts.tweet(topic, extra_instruction=extra_instruction)
    return _call_gemini(prompt)


def generate_blog_outline(topic: str, extra_instruction: str = "") -> str:
    """Generate a blog outline with 1 title and 4-6 described sections."""
    prompt = prompts.blog_outline(topic, extra_instruction=extra_instruction)
    return _call_gemini(prompt)


def _generate_by_type(
    content_type: str,
    topic: str,
    tone: str | None = None,
    extra_instruction: str = "",
) -> str:
    """Route generation to the correct helper based on content type."""
    if content_type == "caption":
        return generate_caption(
            topic,
            tone=tone or "casual",
            extra_instruction=extra_instruction,
        )
    if content_type == "tweet":
        return generate_tweet(topic, extra_instruction=extra_instruction)
    if content_type == "blog_outline":
        return generate_blog_outline(topic, extra_instruction=extra_instruction)
    raise ValueError(f"Unsupported content type: {content_type}")


def _prompt_for_menu_choice() -> str | None:
    """Display the main menu and return the chosen action, or None to quit."""
    print("Main Menu:")
    print("  1. Caption")
    print("  2. Tweet")
    print("  3. Blog outline")
    print("  4. View history")
    print("  5. Quit")

    aliases = {
        "1": "caption",
        "caption": "caption",
        "2": "tweet",
        "tweet": "tweet",
        "3": "blog_outline",
        "blog outline": "blog_outline",
        "blog": "blog_outline",
        "4": "history",
        "view history": "history",
        "history": "history",
        "5": "quit",
        "quit": "quit",
    }

    while True:
        raw_choice = input("Choose an option (1-5): ").strip().lower()
        if raw_choice in aliases:
            action = aliases[raw_choice]
            return None if action == "quit" else action
        print("Invalid option. Please enter 1, 2, 3, 4, or 5.\n")


def _prompt_for_topic() -> str | None:
    """Prompt the user for a non-empty topic, or return None to quit."""
    while True:
        topic = input("Enter a topic (or type quit to exit): ").strip()
        if topic.lower() == "quit":
            return None
        if topic:
            return topic
        print("Topic cannot be empty. Please enter a topic (or type quit to exit).\n")


def _prompt_for_tone() -> str | None:
    """Require the user to select exactly one caption tone, or return None to quit."""
    print("\nSelect one tone:")
    for number, tone_key in TONE_MENU.items():
        print(f"  {number}. {TONE_VARIATIONS[tone_key]['label']}")

    while True:
        raw_choice = input(
            "Enter your choice (1-3 or tone name, or type quit to exit): "
        ).strip().lower()

        if raw_choice == "quit":
            return None
        if raw_choice in TONE_MENU:
            return TONE_MENU[raw_choice]
        if raw_choice in TONE_VARIATIONS:
            return raw_choice

        print(
            "Invalid choice. Please enter 1 (Casual), 2 (Funny), "
            "3 (Professional), or type quit to exit.\n"
        )


def _display_output(
    content_type: str,
    topic: str,
    output: str,
    tone: str | None = None,
    instruction: str = "",
) -> None:
    """Print generated content inside a clean, readable terminal block."""
    label = CONTENT_LABELS.get(content_type, content_type.title())
    header_parts = [f"Type: {label}", f"Topic: {topic}"]
    if tone:
        header_parts.append(f"Tone: {tone.capitalize()}")
    if instruction:
        header_parts.append(f"Modified: {instruction}")
    header_parts.append(f"Model: {MODEL_NAME}")

    print("-" * 55)
    print(" | ".join(header_parts))
    print("-" * 55)
    print(output)
    print("-" * 55 + "\n", flush=True)


def _run_generation_and_regenerate_loop(
    history: ContentHistory,
    content_type: str,
    topic: str,
    tone: str | None = None,
) -> bool:
    """Run generation and allow repeating the last request with modified instructions.

    Returns:
        True to return to the main menu, False if the user typed `quit`.
    """
    label = CONTENT_LABELS.get(content_type, content_type.title())
    instruction = ""

    while True:
        if instruction:
            print(
                f"\nRegenerating {label.lower()} for '{topic}' "
                f"with instruction: '{instruction}'...\n",
                flush=True,
            )
        elif content_type == "caption" and tone:
            print(f"\nGenerating 3 {tone} captions for '{topic}'...\n", flush=True)
        else:
            print(f"\nGenerating {label.lower()} for '{topic}'...\n", flush=True)

        try:
            output = _generate_by_type(
                content_type=content_type,
                topic=topic,
                tone=tone,
                extra_instruction=instruction,
            )
        except (ValueError, CaptionGeneratorError) as error:
            print(f"Error: {error}\n", flush=True)
            return True

        history.add(
            content_type=content_type,
            topic=topic,
            output=output,
            tone=tone,
            instruction=instruction or None,
        )
        _display_output(
            content_type=content_type,
            topic=topic,
            output=output,
            tone=tone,
            instruction=instruction,
        )

        # Offer to regenerate the last request with a modified instruction.
        while True:
            regen_choice = input(
                "Regenerate with a modified instruction? (y/n, or type quit to exit): "
            ).strip().lower()

            if regen_choice == "quit":
                return False
            if regen_choice in ("n", "no", ""):
                print()
                return True
            if regen_choice in ("y", "yes"):
                new_instruction = input(
                    "Enter modified instruction (e.g., 'Make it shorter.'): "
                ).strip()
                if new_instruction.lower() == "quit":
                    return False
                if not new_instruction:
                    print("Instruction cannot be empty. Please try again.\n")
                    continue
                instruction = new_instruction
                break

            print("Please enter 'y' for yes, 'n' for no, or 'quit' to exit.\n")


def main() -> int:
    """Run the interactive ContentForge terminal application."""
    print("=" * 55)
    print("   ContentForge — AI Content Generator (Gemini AI)")
    print("=" * 55)
    print("Type 'quit' at any prompt to save history and exit.\n")

    # Verify that the API key is configured before starting the menu loop.
    try:
        _load_api_key()
    except CaptionGeneratorError as error:
        print(f"Configuration Error: {error}")
        return 1

    # Load previous generation history from history.json if it exists.
    history = ContentHistory(filepath=HISTORY_PATH)
    loaded_count = history.load()
    if loaded_count:
        print(f"Loaded {loaded_count} saved item(s) from {HISTORY_PATH.name}.\n")

    try:
        while True:
            action = _prompt_for_menu_choice()
            if action is None:
                break

            if action == "history":
                print("\n" + "=" * 55)
                print("   Generation History")
                print("=" * 55)
                print(history.format_entries())
                print("=" * 55 + "\n", flush=True)
                continue

            topic = _prompt_for_topic()
            if topic is None:
                break

            tone: str | None = None
            if action == "caption":
                tone = _prompt_for_tone()
                if tone is None:
                    break

            keep_running = _run_generation_and_regenerate_loop(
                history=history,
                content_type=action,
                topic=topic,
                tone=tone,
            )
            if not keep_running:
                break

    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        if history.save():
            print(f"\nSaved {len(history.entries)} item(s) to {HISTORY_PATH.name}.")
        print("Thank you for using AI Caption Generator!")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
