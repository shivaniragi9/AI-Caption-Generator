"""Persistent content history management for ContentForge."""

import json
from datetime import datetime
from pathlib import Path


class ContentHistory:
    """Stores generated content items in memory and persists them to JSON.

    Each entry records:
    - content_type: 'caption', 'tweet', or 'blog_outline'
    - topic: the user's input topic
    - output: the text returned by Gemini
    - timestamp: when the entry was created (YYYY-MM-DD HH:MM:SS)
    """

    def __init__(self, filepath: str | Path = "history.json") -> None:
        self.filepath = Path(filepath)
        self.entries: list[dict[str, str]] = []

    def add(
        self,
        content_type: str,
        topic: str,
        output: str,
        tone: str | None = None,
        instruction: str | None = None,
    ) -> dict[str, str]:
        """Add a new generated item to history and return the stored entry."""
        entry: dict[str, str] = {
            "content_type": content_type,
            "topic": topic,
            "output": output,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        if tone:
            entry["tone"] = tone
        if instruction:
            entry["instruction"] = instruction

        self.entries.append(entry)
        return entry

    def get_all(self) -> list[dict[str, str]]:
        """Return a copy of all stored history entries."""
        return list(self.entries)

    def is_empty(self) -> bool:
        """Return True if no history items have been recorded yet."""
        return len(self.entries) == 0

    def format_entries(self) -> str:
        """Format all history entries for clean terminal display."""
        if not self.entries:
            return "No history yet. Generate a caption, tweet, or blog outline first!"

        blocks: list[str] = []
        for index, entry in enumerate(self.entries, start=1):
            content_label = entry.get("content_type", "unknown").replace("_", " ").title()
            topic = entry.get("topic", "(no topic)")
            timestamp = entry.get("timestamp", "(no timestamp)")
            header_parts = [f"#{index} [{content_label}]", f"Topic: {topic}"]

            tone = entry.get("tone")
            if tone:
                header_parts.append(f"Tone: {tone.capitalize()}")

            instruction = entry.get("instruction")
            if instruction:
                header_parts.append(f"Instruction: {instruction}")

            header_parts.append(f"Time: {timestamp}")
            header = " | ".join(header_parts)
            output = entry.get("output", "").strip()
            blocks.append(f"{header}\n{'-' * 55}\n{output}")

        return "\n\n".join(blocks)

    def load(self) -> int:
        """Load saved entries from `self.filepath`.

        Returns the number of entries loaded. If the file does not exist yet
        or contains invalid JSON, starts safely with an empty list.
        """
        if not self.filepath.exists():
            self.entries = []
            return 0

        try:
            raw_text = self.filepath.read_text(encoding="utf-8").strip()
            if not raw_text:
                self.entries = []
                return 0

            data = json.loads(raw_text)
            if not isinstance(data, list):
                print(
                    f"[WARNING] '{self.filepath.name}' has an unexpected format. "
                    "Starting with empty history.",
                    flush=True,
                )
                self.entries = []
                return 0

            # Keep only valid dictionary entries.
            self.entries = [item for item in data if isinstance(item, dict)]
            return len(self.entries)
        except (OSError, json.JSONDecodeError) as error:
            print(
                f"[WARNING] Could not load '{self.filepath.name}' ({error}). "
                "Starting with empty history.",
                flush=True,
            )
            self.entries = []
            return 0

    def save(self) -> bool:
        """Save all current entries to `self.filepath` as readable JSON."""
        try:
            self.filepath.write_text(
                json.dumps(self.entries, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            return True
        except OSError as error:
            print(
                f"[WARNING] Could not save history to '{self.filepath.name}': {error}",
                flush=True,
            )
            return False

