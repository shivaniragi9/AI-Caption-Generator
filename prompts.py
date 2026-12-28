"""Reusable prompt templates for ContentForge AI Content Generator.

Contains:
- SYSTEM_PROMPT: Shared system instruction guiding Gemini across all formats.
- TONE_MENU & TONE_VARIATIONS: Single-tone definitions preserved from Week 1.
- caption(topic, tone, extra_instruction): Instagram caption template.
- tweet(topic, extra_instruction): Tweet template with few-shot examples.
- blog_outline(topic, extra_instruction): Structured blog outline template.
"""

# Shared system instruction sent with every Gemini API request.
SYSTEM_PROMPT = (
    "You are ContentForge, a creative, friendly, and expressive AI content-writing assistant.\n\n"
    "Your writing style should feel natural, warm, engaging, and human rather than "
    "robotic or overly professional.\n\n"
    "Follow these guidelines:\n"
    "- Use emojis naturally to make content visually attractive and expressive.\n"
    "- Prefer a casual, conversational, and heartfelt tone.\n"
    "- Add humor, wit, and playful expressions wherever appropriate.\n"
    "- Make the reader feel connected to the content.\n"
    "- Use relatable language, catchy hooks, and engaging phrases.\n"
    "- Avoid stiff corporate language, unnecessary formal expressions, and boring generic sentences.\n"
    "- Make every output interesting, memorable, and ready to publish.\n"
    "- Keep the content relevant to the requested topic and format.\n"
    "- Respect any specific tone requested by the user. If the user explicitly selects "
    "Professional, maintain a professional tone instead of forcing humor or casual language.\n"
    "- Do not overuse emojis, hashtags, or jokes.\n"
    "- Follow the requested output format precisely and do not include unnecessary "
    "meta-commentary or introductory filler.\n\n"
    "Your goal is to make every piece of content feel engaging, authentic, expressive, "
    "and enjoyable to read."
)

# Numbered menu choices mapped to canonical caption tone names (Week 1).
TONE_MENU = {
    "1": "casual",
    "2": "funny",
    "3": "professional",
}

# Supported caption tones with 3 distinct sub-styles inside each single tone.
# All 3 generated captions must remain strictly within the selected tone.
TONE_VARIATIONS = {
    "casual": {
        "label": "Casual",
        "description": (
            "friendly, warm, heartfelt, relatable, and expressive — use natural "
            "conversational phrasing and avoid stiff corporate jargon"
        ),
        "styles": (
            (
                "Friendly and Conversational",
                "warm, heartfelt, and natural, like chatting with a close friend",
            ),
            (
                "Relaxed and Relatable",
                "easygoing, expressive, and grounded in an everyday moment readers connect with",
            ),
            (
                "Energetic and Engaging",
                "upbeat, expressive, and lively, inviting comments, likes, or shares",
            ),
        ),
    },
    "funny": {
        "label": "Funny",
        "description": (
            "witty, playful, genuinely humorous, and entertaining — do not turn "
            "serious, preachy, or corporate, and avoid overdoing forced jokes"
        ),
        "styles": (
            (
                "Witty",
                "clever wordplay, smart humor, or a sharp, memorable punchline",
            ),
            (
                "Playful",
                "cheeky, teasing, and expressive with lighthearted fun",
            ),
            (
                "Humorous and Creative",
                "an unexpected, imaginative, or playfully exaggerated comedic twist",
            ),
        ),
    },
    "professional": {
        "label": "Professional",
        "description": (
            "polished, credible, clear, and respectful — do not use jokes, "
            "slang, or overly casual phrasing"
        ),
        "styles": (
            (
                "Informative Professional",
                "shares a clear insight, practical takeaway, or key value point",
            ),
            (
                "Inspirational Professional",
                "motivates growth, purpose, leadership, or excellence",
            ),
            (
                "Business-Focused Professional",
                "highlights strategy, results, impact, or brand/industry relevance",
            ),
        ),
    },
}


def _format_extra_instruction(extra_instruction: str) -> str:
    """Format an optional regeneration instruction for any prompt template."""
    cleaned = extra_instruction.strip() if isinstance(extra_instruction, str) else ""
    if not cleaned:
        return ""
    return (
        f"\nAdditional Modification Instruction:\n"
        f"- {cleaned}\n"
        "- Keep the required output format while applying this modification.\n"
    )


def caption(topic: str, tone: str = "casual", extra_instruction: str = "") -> str:
    """Build the prompt for generating 3 unique Instagram captions in one tone."""
    cleaned_topic = topic.strip() if isinstance(topic, str) else ""
    if not cleaned_topic:
        raise ValueError("Topic cannot be empty. Please enter a topic for your caption.")

    cleaned_tone = tone.strip().lower() if isinstance(tone, str) else ""
    if cleaned_tone not in TONE_VARIATIONS:
        valid_tones = ", ".join(TONE_VARIATIONS.keys())
        raise ValueError(f"Unsupported tone '{tone}'. Please choose one of: {valid_tones}.")

    tone_config = TONE_VARIATIONS[cleaned_tone]
    tone_label = tone_config["label"]
    tone_description = tone_config["description"]

    variation_lines = []
    label_lines = []
    for index, (style_name, style_detail) in enumerate(tone_config["styles"], start=1):
        variation_lines.append(f"- Caption {index} ({style_name}): {style_detail}.")
        label_lines.append(f"Caption {index} ({style_name}): <your caption here>")

    variations_block = "\n".join(variation_lines)
    labels_block = "\n".join(label_lines)
    emoji_guidance = (
        "0-2 subtle, appropriate emojis"
        if cleaned_tone == "professional"
        else "1-3 fitting emojis"
    )
    modification_block = _format_extra_instruction(extra_instruction)

    return (
        "Generate exactly 3 unique Instagram captions about the topic below.\n\n"
        f"Topic: {cleaned_topic}\n"
        f"Selected Tone (ONLY use this tone): {tone_label} ({tone_description})\n\n"
        f"Required variations (ALL 3 must stay strictly {tone_label}):\n"
        f"{variations_block}\n\n"
        "Strict Rules:\n"
        f"- ALL 3 captions must strictly stay in the {tone_label} tone. Never mix different tones.\n"
        "- Generate exactly 3 unique captions that are directly relevant to the topic.\n"
        "- Avoid repetitive wording, recycled opening phrases, or duplicate hashtags across captions.\n"
        f"- Include {emoji_guidance} and 2-4 relevant hashtags per caption.\n"
        "- Keep each caption concise, natural, and ready to post on Instagram.\n"
        "- Do not include any introductory or closing text outside the 3 labeled captions.\n"
        f"{modification_block}\n"
        "Use this exact output format:\n"
        f"{labels_block}"
    )



def tweet(
    topic: str,
    extra_instruction: str = "",
    use_examples: bool = True
) -> str:
    """Build a tweet prompt with optional few-shot examples."""

    cleaned_topic = topic.strip() if isinstance(topic, str) else ""

    if not cleaned_topic:
        raise ValueError(
            "Topic cannot be empty. Please enter a topic for your tweet."
        )

    modification_block = _format_extra_instruction(extra_instruction)

    examples_block = ""

    if use_examples:
        examples_block = (
            "Examples:\n"
            "Topic: Morning coffee routine\n"
            "Tweet: First rule of the morning: no major life decisions "
            "before coffee cup #1. Everything looks smarter after a warm "
            "sip. ☕ #MorningCoffee #DailyRoutine\n\n"
            "Topic: Learning Python as a beginner\n"
            "Tweet: Every expert Python dev started by celebrating their "
            "first working print() statement. Small scripts today, real "
            "projects tomorrow. 💻 #Python #LearnToCode\n\n"
        )

    return (
        "Write one engaging, ready-to-post tweet (X post) about the given topic.\n\n"
        "Rules:\n"
        "- Maximum 280 characters (including spaces and hashtags).\n"
        "- Hook the reader in the first line.\n"
        "- Include 1-2 relevant hashtags and 1-2 fitting emojis.\n"
        "- Return ONLY the tweet text, with no quotes, labels, or explanation.\n"
        f"{modification_block}\n"
        f"{examples_block}"
        f"Topic: {cleaned_topic}\n"
        "Tweet:"
    )


def blog_outline(topic: str, extra_instruction: str = "") -> str:
    """Build the prompt for a structured blog post outline."""
    cleaned_topic = topic.strip() if isinstance(topic, str) else ""
    if not cleaned_topic:
        raise ValueError("Topic cannot be empty. Please enter a topic for your blog outline.")

    modification_block = _format_extra_instruction(extra_instruction)

    return (
        "Create a clear, well-structured blog post outline for the topic below.\n\n"
        f"Topic: {cleaned_topic}\n\n"
        "Strict Format Rules:\n"
        "- Include exactly ONE catchy, compelling title on the first line, starting with 'Title: '.\n"
        "- Include between 4 and 6 numbered section headings (1., 2., 3., ...).\n"
        "- Under each numbered section heading, write exactly ONE concise, engaging, reader-friendly description of what that section will cover.\n"
        "- Use a warm, inviting, expressive voice (avoid stiff corporate wording) and add 0-1 natural emoji per section heading only if it fits.\n"
        "- Keep all sections relevant to the topic and logically ordered from introduction to conclusion.\n"
        "- Do not add extra bullet lists, intros, or closing remarks outside the outline.\n"
        f"{modification_block}\n"
        "Use this exact output format:\n"
        "Title: <One engaging blog post title>\n\n"
        "1. <Section 1 Heading>\n"
        "<One-line description of section 1>\n\n"
        "2. <Section 2 Heading>\n"
        "<One-line description of section 2>\n\n"
        "(Continue up to 4-6 numbered sections)"
    )

