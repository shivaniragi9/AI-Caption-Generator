# ContentForge — AI Social Media & Content Generator

**ContentForge** is a beginner-friendly Python terminal application powered by the **Google Gemini API**. It helps creators, students, and developers quickly generate **Instagram captions**, **tweets**, and **blog post outlines** from any topic—complete with tone control, custom regeneration, and persistent local history.

---

## Project Overview & Purpose

Writing fresh, engaging content across multiple platforms takes time. Built across **Week 1** (core Gemini caption generator) and **Week 2** (multi-format content engine with history and regeneration), **ContentForge** provides one simple command-line tool that:

1. Lets you choose between **Caption**, **Tweet**, or **Blog outline** from an interactive menu.
2. Applies a reusable **ContentForge** system prompt (`SYSTEM_PROMPT`) for warm, expressive, engaging, human-sounding writing—while keeping **Professional** captions strictly polished.
3. Lets you **regenerate** the last output with a custom instruction (such as `"Make it shorter."`) until you are happy with it.
4. Automatically records every generation with a **timestamp** and saves it to `history.json` so your past outputs remain available the next time you run the app.

---

## Features

- **Instagram Caption Generation (3 Variations)** — Produces 3 distinct, labeled caption variations for your topic, all strictly in the single selected tone (never mixing tones), with natural emojis and relevant hashtags.
- **Tweet Generation (Max 280 Characters)** — Creates one catchy, ready-to-post tweet using **2 few-shot examples** inside the prompt for consistent style and formatting.
- **Blog Outline Generation (4–6 Sections)** — Generates 1 engaging blog post title (`Title: ...`) followed by **4–6 numbered section headings**, each with a concise one-line description.
- **Three Caption Tones** — Choose exactly one tone per caption request:
  | Tone | Menu Choice | 3 Generated Variations |
  | --- | --- | --- |
  | **Casual** | `1` or `casual` | Friendly and Conversational, Relaxed and Relatable, Energetic and Engaging |
  | **Funny** | `2` or `funny` | Witty, Playful, Humorous and Creative |
  | **Professional** | `3` or `professional` | Informative Professional, Inspirational Professional, Business-Focused Professional |
- **Regeneration with Custom Instructions** — After any generation, enter `y` to repeat the same request with a modified instruction (for example, `"Make it shorter."` or `"Focus on beginners."`). Every regenerated version is also saved to history.
- **Content History with Timestamps** — View all saved generations from the main menu (`4. View history`), showing the content type, topic, optional tone/instruction, timestamp, and generated output.
- **Persistent History (`history.json`)** — Uses the `ContentHistory` class (`history.py`) to load saved items on startup and write them back to `history.json` when exiting (including `5. Quit`, typing `quit`, or pressing `Ctrl+C`).
- **Reliable Error Handling & Debugging** — Uses a consistent Gemini model (`gemini-3.5-flash-lite`) with a 15-second per-request timeout, automatic retries (up to 3 attempts, waiting `2s` then `4s`) for transient server errors (`HTTP 500`, `502`, `503`, `504`), safe response text extraction, real-time `[DEBUG]` status logs, and friendly messages for missing/invalid API keys, quota limits (`HTTP 429`), network errors, and empty/blocked responses.

---

## Technologies Used

- **Python 3.10+** — Core language (uses modern union type hints such as `str | None`).
- **Google Gemini API (`gemini-3.5-flash-lite`)** — Generates captions, tweets, and blog outlines.
- **`google-genai`** — Official Google Gemini Python SDK.
- **`python-dotenv`** — Loads `GEMINI_API_KEY` securely from the local `.env` file.
- **Git** — Version control and repository management.

---

## Project Folder Structure

```text
AI-Caption-Generator/
│
├── main.py            # Main CLI menu, Gemini API client, retries, and regenerate loop
├── prompts.py         # Reusable SYSTEM_PROMPT and templates (caption, tweet, blog_outline)
├── history.py         # ContentHistory class for in-memory and JSON history persistence
├── history.json       # Local saved generation history (created/updated on exit)
├── .env               # Your local API key (ignored by Git — never commit!)
├── .env.example       # Safe placeholder template showing the required variable format
├── .gitignore         # Keeps .env, .venv/, __pycache__/, and *.pyc out of Git
├── requirements.txt   # Python dependencies (google-genai, python-dotenv)
└── README.md          # Project documentation
```

> **Note:** Local `.git/` and `__pycache__/` folders are created automatically by Git and Python.

---

## Installation Instructions

All commands below work in **Windows PowerShell**.

### Prerequisites

- **Python 3.10 or newer** — Verify with `python --version` (download from [python.org/downloads](https://www.python.org/downloads/) if needed, checking **"Add Python to PATH"**).
- **Git** — Verify with `git --version` (download from [git-scm.com](https://git-scm.com/downloads) if needed).
- A free **Google account** (for Google AI Studio) and an active internet connection.

### Setup Steps

1. **Clone the repository** (replace `<your-username>` with the GitHub username hosting the repo):

   ```powershell
   git clone https://github.com/<your-username>/AI-Caption-Generator.git
   cd AI-Caption-Generator
   ```

2. **Create and activate a virtual environment** *(recommended)*:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   > If PowerShell blocks script activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.

3. **Install dependencies:**

   ```powershell
   pip install -r requirements.txt
   ```

---

## How to Configure the Gemini API Key Using `.env`

1. Go to [Google AI Studio](https://aistudio.google.com/) and sign in with your Google account.
2. Click **Get API key** (or open the **API keys** section).
3. Click **Create API key** and copy the generated key.
4. Create your `.env` file by copying `.env.example` (if `.env` does not already exist):

   ```powershell
   Copy-Item .env.example .env
   ```

5. Open `.env` and replace the placeholder (`UR_API_NAME` from `.env.example` or `your_api_key_here`) with your real key:

   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key
   ```

6. Save the file without quotes or extra spaces around `=`.

> **Note:** Free-tier Gemini API keys have rate limits (requests per minute/day). You can check your usage in Google AI Studio.

---

## How to Run the Application

From inside the `AI-Caption-Generator` folder (with your virtual environment activated, if used), run:

```powershell
python main.py
```

- On startup, ContentForge verifies that `GEMINI_API_KEY` is configured and loads any existing entries from `history.json`.
- At any prompt, you can type `quit` (case-insensitive, extra spaces ignored) or press `Ctrl+C` to save `history.json` and exit immediately without making another API request.

---

## Example Menu and Usage

> *Illustrative example — actual outputs generated by Gemini vary on every run.*

```text
=======================================================
   ContentForge — AI Content Generator (Gemini AI)
=======================================================
Type 'quit' at any prompt to save history and exit.

Main Menu:
  1. Caption
  2. Tweet
  3. Blog outline
  4. View history
  5. Quit
Choose an option (1-5): 1
Enter a topic (or type quit to exit): Morning coffee ritual

Select one tone:
  1. Casual
  2. Funny
  3. Professional
Enter your choice (1-3 or tone name, or type quit to exit): 1

Generating 3 casual captions for 'Morning coffee ritual'...

[DEBUG] Sending request to Gemini model 'gemini-3.5-flash-lite' (attempt 1/3, timeout: 15s)...
[DEBUG] Response received from 'gemini-3.5-flash-lite' in 1.76s.
[DEBUG] Extracted 695 characters of generated text.
-------------------------------------------------------
Type: Caption | Topic: Morning coffee ritual | Tone: Casual | Model: gemini-3.5-flash-lite
-------------------------------------------------------
Caption 1 (Friendly and Conversational): Good morning, friend! ☀️ Pouring my favorite mug and taking a quiet moment before the day gets busy. How are you taking yours today? ☕️ #MorningRitual #CoffeeLovers #SlowLiving

Caption 2 (Relaxed and Relatable): Me: I'm going to bed early tonight. Also me: wide awake at midnight purely excited for this exact morning cup. 🛋️☕️ Worth it. #CoffeeTime #MorningVibes #Relatable

Caption 3 (Energetic and Engaging): Fuel is officially secured and I'm ready to conquer the universe (or at least fold that pile of laundry) ⚡️ Drop your favorite coffee order below! 👇☕️ #ButFirstCoffee #MorningMotivation #CoffeeGram
-------------------------------------------------------

Regenerate with a modified instruction? (y/n, or type quit to exit): y
Enter modified instruction (e.g., 'Make it shorter.'): Make it shorter.

Regenerating caption for 'Morning coffee ritual' with instruction: 'Make it shorter.'...
...

Main Menu:
  1. Caption
  2. Tweet
  3. Blog outline
  4. View history
  5. Quit
Choose an option (1-5): 5

Saved 2 item(s) to history.json.
Thank you for using AI Caption Generator!
```

### Quick Guide to Menu Options

| Option | Input | What It Does |
| --- | --- | --- |
| **1. Caption** | `1` or `caption` | Prompts for a topic and tone (`1`–`3`), then generates 3 unique labeled Instagram captions. |
| **2. Tweet** | `2` or `tweet` | Prompts for a topic and generates 1 concise tweet (max 280 chars) guided by few-shot examples. |
| **3. Blog outline** | `3` or `blog outline` | Prompts for a topic and generates 1 title plus 4–6 numbered headings with one-line descriptions. |
| **4. View history** | `4` or `history` | Prints all saved entries with content type, topic, optional tone/instruction, and timestamp. |
| **5. Quit** | `5` or `quit` | Saves current entries to `history.json` and exits cleanly without making another API call. |

---

## GitHub Security Note

**Never commit or push your actual Gemini API key to GitHub.**

- Store your real key **only** inside your local `.env` file.
- `.gitignore` already excludes `.env`, `.venv/`, `__pycache__/`, and `*.pyc`.
- Only commit **`.env.example`** (with a placeholder value, never a real key) so other users know which variable to configure.
- `main.py` reads `GEMINI_API_KEY` from environment variables via `python-dotenv` and never hardcodes, logs, or prints it.
- Before committing, check `git status` in PowerShell to confirm `.env` is **not** listed:
  ```powershell
  git status
  ```
- If you ever accidentally expose or commit a real API key, **revoke it immediately** in [Google AI Studio](https://aistudio.google.com/) and create a new key.
- *(Optional)* If you do not want to share your personal generated outputs, consider adding `history.json` to `.gitignore` as well before pushing to a public repository.
