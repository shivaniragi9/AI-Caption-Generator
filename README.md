# AI Caption Generator

A beginner-friendly terminal application built with Python and the **Google Gemini API** that generates **3 unique Instagram caption options** for any topic you enter. Choose from three writing tones—**casual**, **funny**, or **professional**—and keep generating captions in a simple loop until you type `quit`.

## Features

- Generates **3 unique Instagram captions** per request using Gemini AI
- Supports three tones: **casual**, **funny**, and **professional**
- Interactive command-line loop so you can enter as many topics as you want
- Clean exit with `quit` (or `Ctrl+C`)
- Secure API key loading via `.env` and `python-dotenv` (keys are never hardcoded or printed)
- Beginner-friendly error handling for:
  - Missing or placeholder API keys
  - Invalid or unauthorized API keys
  - Network or connection errors
  - API quota and rate-limit errors (`HTTP 429`)
  - Temporary server overload (`HTTP 503`) with automatic retry (up to 3 attempts, waiting 2s then 4s)
  - Empty topics and invalid tone choices

## Technologies Used

- **Python 3.10+**
- **Google Gemini API** (`gemini-3.8-flash`)
- **`google-genai`** (official Google Gemini Python SDK)
- **`python-dotenv`** (loads environment variables from `.env`)
- **Git & GitHub** (version control and project hosting)

## Project Folder Structure

```text
AI-Caption-Generator/
│
├── main.py            # Main CLI application and Gemini API logic
├── .env               # Your local API key (ignored by Git)
├── .env.example       # Safe example config showing required variable format
├── .gitignore         # Keeps secrets and temporary files out of Git
├── requirements.txt   # Python dependencies
└── README.md          # Project documentation
```

## Python Installation Requirements

Make sure you have **Python 3.10 or newer** installed. Check your version with:

```bash
python --version
```

If Python is not installed, download it from [python.org/downloads](https://www.python.org/downloads/). On Windows, check the **"Add Python to PATH"** box during installation.

## Installation Commands

1. Open a terminal inside the `AI-Caption-Generator` folder:

```bash
cd AI-Caption-Generator
```

2. *(Recommended)* Create and activate a virtual environment:

- **Windows (PowerShell):**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

3. Install the required packages:

```bash
pip install -r requirements.txt
```

## How to Obtain a Free Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/).
2. Sign in with your Google account.
3. Click **Get API key** (or open the API keys section in the sidebar).
4. Click **Create API key** and copy the generated key.
5. Keep this key private—never share it publicly or push it to GitHub.

> **Note:** On the Gemini API free tier, rate limits apply (requests per minute/day), and prompts may be reviewed to improve Google products. Avoid sending sensitive or private information.

## How to Configure the `.env` File

1. Open the `.env` file in the `AI-Caption-Generator` folder (or copy `.env.example` to `.env` if you cloned the repository from GitHub).
2. Replace `your_api_key_here` with your real API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

3. Save the file. Do **not** add quotes or extra spaces around the key.

## How to Run the Application

Make sure your virtual environment is activated (if you created one), then run:

```bash
python main.py
```

## Example Terminal Interaction

> *Illustrative example — actual captions returned by Gemini will vary on each run.*

```text
=======================================================
   AI Social Media Caption Generator (Gemini AI)
=======================================================
Available tones: casual, funny, professional
Type 'quit' at any prompt to exit.

Enter a topic (or type quit to exit): Morning coffee by the window
Choose a tone (casual / funny / professional) [default: casual]: funny

Generating 3 funny captions for 'Morning coffee by the window'...

-------------------------------------------------------
Topic: Morning coffee by the window | Tone: Funny
-------------------------------------------------------
1. Staring out the window like I'm in a movie, mostly hoping my coffee unlocks my brain. ☕🎬 #MorningCoffee #CoffeeHumor #Relatable
2. Relationship status: waiting for this cup to turn me into a functioning adult. 😂☕ #CoffeeFirst #WindowViews #MorningVibes
3. Good morning to everyone except whoever invented 7 AM meetings before cup #2. ☀️☕ #CaffeineLife #WorkFromHome
-------------------------------------------------------

Enter a topic (or type quit to exit): quit

Thank you for using AI Caption Generator!
```

## Common Errors and Solutions

| Error | Cause | Solution |
| --- | --- | --- |
| `Configuration Error: GEMINI_API_KEY is missing or still set to the placeholder value.` | `.env` still has `your_api_key_here` or is missing. | Open `.env` and paste your real key from Google AI Studio. |
| `Invalid or unauthorized API key.` | Key was copied incorrectly, revoked, or has extra spaces. | Verify `GEMINI_API_KEY` in `.env` and generate a new key if needed. |
| `API quota or rate limit reached (HTTP 429).` | Too many requests sent in a short time or daily limit hit. | Wait a minute and try again, or check your quota in Google AI Studio. |
| `Google Gemini is currently busy or unavailable (HTTP 503) after 3 attempts.` | Gemini servers are temporarily overloaded. | The app already retried automatically (waiting 2s, then 4s). Wait a minute and try again. |
| `Network error: Could not connect to the Gemini API.` | No internet connection, VPN/firewall issue, or DNS error. | Check your internet connection and retry. |
| `ModuleNotFoundError: No module named 'google'` or `'dotenv'` | Dependencies are not installed in the active Python environment. | Activate your virtual environment and run `pip install -r requirements.txt`. |
| `Topic cannot be empty.` | You pressed Enter without typing a topic. | Enter a short description/topic, or type `quit` to exit. |

## GitHub Upload Instructions

Before pushing to GitHub, verify that `.env` is ignored so your secret key is never uploaded.

1. Initialize a Git repository inside `AI-Caption-Generator`:

```bash
git init
```

2. Check which files will be staged (confirm `.env` is **not** listed):

```bash
git status
```

3. Stage and commit the files:

```bash
git add .
git commit -m "Initial commit: AI Social Media Caption Generator"
```

4. Create a new empty repository on [GitHub](https://github.com/new) named `AI-Caption-Generator`.

5. Link your local repository and push it to GitHub (replace `<your-username>` with your GitHub username):

```bash
git branch -M main
git remote add origin https://github.com/<your-username>/AI-Caption-Generator.git
git push -u origin main
```

