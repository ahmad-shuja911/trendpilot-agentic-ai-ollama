"""Prompt templates and platform rules for TrendPilot.

Every prompt starts with a "TASK: ..." marker line. The marker helps the model stay on
task and lets the unit tests plug in a fake model.
"""

PLATFORM_RULES = {
    "LinkedIn": {
        "max_chars": 1300, "hashtags": (3, 5), "reel_seconds": 45,
        "style": ("Professional storytelling. Short paragraphs of one or two lines with blank lines between them. "
                  "Open with a strong one-line hook. End with a question or a call to action. At most one emoji."),
    },
    "Instagram Reels": {
        "max_chars": 700, "hashtags": (6, 10), "reel_seconds": 30,
        "style": ("Casual, energetic and visual. Short lines, two to four emojis, and a clear call to action "
                  "(save, share or comment)."),
    },
    "TikTok": {
        "max_chars": 400, "hashtags": (3, 6), "reel_seconds": 30,
        "style": "Very short, playful and direct. One or two emojis. A call to action to follow or comment.",
    },
    "YouTube Shorts": {
        "max_chars": 500, "hashtags": (3, 5), "reel_seconds": 45,
        "style": "Clear and curiosity-driven. The caption supports the video and ends with a call to action.",
    },
    "X / Twitter": {
        "max_chars": 280, "hashtags": (1, 2), "reel_seconds": 30,
        "style": "One punchy post that is 280 characters or fewer in total. No filler words.",
    },
    "Facebook": {
        "max_chars": 800, "hashtags": (1, 3), "reel_seconds": 45,
        "style": "Conversational and friendly, like talking to a friend. End with a question that invites comments.",
    },
}

PLATFORMS = list(PLATFORM_RULES)
TONES = [
    "Professional but exciting", "Motivational", "Funny / humorous",
    "Short and catchy", "Meme style", "Inspirational", "Educational",
]
OUTPUT_TYPES = ["Post", "Reel script", "Post + Reel script", "Full content plan"]

SYSTEM_PROMPT = (
    "You are TrendPilot, an expert social media content strategist. "
    "Write specific, concrete content in plain language. Avoid cliches such as "
    "'in today's fast-paced world' or 'game-changer'. "
    "Never invent statistics, results, names or claims that the user did not provide. "
    "Follow the requested output format exactly and add no extra commentary."
)


def _facts(facts: str) -> str:
    if facts and facts.strip():
        return ("Facts you may use. Quote numbers exactly as written and keep the same metric names "
                "(for example, mAP is not 'accuracy'). Do not add any other numbers, percentages, "
                "improvements or comparisons:\n"
                f"{facts.strip()}\n")
    return "No metrics or facts were provided, so do not use any numbers, percentages or statistics.\n"


NO_PLACEHOLDERS = ("Write finished text only. Never use square brackets, angle brackets or placeholders such as "
                   "[Company Name], [Link] or [Your Answer]. If a detail is unknown, leave it out.")


NO_INVENTING = ("Do not invent personal events, names, companies, projects, numbers or results. "
                "Do not call results significant, huge, groundbreaking or a breakthrough unless the facts say so. "
                "If no facts are given, write a general, relatable lesson or situation the reader can recognise "
                "(for example 'if you have ever...') instead of claiming things happened to the writer.")

def no_facts_rule(facts: str) -> str:
    """When the user gave no facts, stop the model from making up a specific project or incident."""
    if facts and facts.strip():
        return ""
    return ("The user gave no details about their own work, so write about the general experience of this topic "
            "(common challenges, lessons, questions). Do not name any specific system, sensor, algorithm, tool, "
            "company, dataset or result, and do not describe a specific incident as if it really happened. "
            "If you need an example, present it as hypothetical (for example 'imagine ...').\n")


TONE_GUIDES = {
    "funny": ("Be genuinely funny: build the joke on a relatable situation, an exaggeration or an unexpected "
              "comparison, and give it a punchline. Do not explain the joke. "
              "Style example (different topic): \"My code works perfectly until someone else runs it.\""),
    "humor": ("Be genuinely funny: build the joke on a relatable situation, an exaggeration or an unexpected "
              "comparison, and give it a punchline. Do not explain the joke. "
              "Style example (different topic): \"My code works perfectly until someone else runs it.\""),
    "meme": ("Write like a meme: a short setup and a punchline, exaggerated emotion, relatable developer pain. "
             "Style example (different topic): \"Me: it works on my machine. Production: hold my beer.\""),
    "motivational": "Warm, encouraging and specific. Name one concrete lesson the reader can use.",
    "inspirational": "Hopeful and personal in voice. End with one lesson the reader can use.",
    "professional": "Clear, confident and factual. No hype words. Say what was done and what was learned.",
    "exciting": "High energy and curiosity-driven, but without exaggerated claims.",
    "short": "Maximum punch in the fewest words. One idea only.",
    "educational": "Teach one clear idea with a simple example.",
}


def tone_guide(tone: str) -> str:
    t = (tone or "").lower()
    for key, text in TONE_GUIDES.items():
        if key in t:
            return f"Tone guide: {text}\n"
    return ""


def _fix(feedback, previous):
    if not feedback:
        return ""
    return ("\nA reviewer found problems with the previous draft. Fix all of them.\n"
            f"Reviewer feedback: {feedback}\nPrevious draft:\n{previous}\n")


def _memory(memory_hint: str) -> str:
    return f"{memory_hint.strip()}\n" if memory_hint and memory_hint.strip() else ""


def goal_prompt(topic, platform, tone, facts, memory_hint):
    return f"""TASK: GOAL_ANALYSIS
You are planning a {platform} content piece.
Topic: {topic}
Tone: {tone}
{_facts(facts)}{_memory(memory_hint)}
Answer in exactly this format and nothing else:
AUDIENCE: <who should read this, one line>
GOAL: <what the content should achieve, one line>
KEY POINTS:
- <point 1>
- <point 2>
- <point 3>
"""


def ideas_prompt(topic, platform, tone, audience, goal, facts, memory_hint):
    return f"""TASK: TREND_IDEAS
Generate exactly 5 different viral content angles for {platform}.
Topic: {topic}
Tone: {tone}
Target audience: {audience}
Goal: {goal}
{_facts(facts)}{_memory(memory_hint)}
A good angle is a lesson, a common mistake, a before/after, a behind-the-scenes look or a myth to bust.
{no_facts_rule(facts)}
Answer with a numbered list, one line each, in this format:
1. <Angle name> - <one sentence describing it>
2. ...
Return only the 5 lines.
"""


def select_prompt(topic, platform, audience, angles):
    listing = "\n".join(f"{i}. {a['title']} - {a['description']}" for i, a in enumerate(angles, 1))
    return f"""TASK: SELECT_ANGLE
Topic: {topic}
Platform: {platform}
Target audience: {audience}
Which of these angles will perform best and feels most authentic?
{listing}
Reply with only the number of the best angle (1 to {len(angles)}).
"""


def caption_prompt(topic, platform, tone, angle, audience, key_points, facts, memory_hint,
                   feedback="", previous=""):
    rules = PLATFORM_RULES[platform]
    points = "\n".join(f"- {p}" for p in key_points) or "- (none)"
    fix = _fix(feedback, previous)
    return f"""TASK: CAPTION
Write a {platform} post.
Topic: {topic}
Tone: {tone}
Chosen angle: {angle['title']} - {angle['description']}
Target audience: {audience}
Key points:
{points}
{_facts(facts)}{_memory(memory_hint)}
Platform rules: {rules['style']} The whole caption must be {rules['max_chars']} characters or fewer.
Do not include hashtags in the caption. The hook must be clear, curious and under 20 words.
{tone_guide(tone)}{NO_PLACEHOLDERS} {NO_INVENTING}
{no_facts_rule(facts)}{fix}
Answer in exactly this format:
HOOK: <one line hook>
CAPTION:
<the full post text, starting with the hook line>
"""


def hashtag_prompt(topic, platform, caption):
    lo, hi = PLATFORM_RULES[platform]["hashtags"]
    return f"""TASK: HASHTAGS
Suggest {lo} to {hi} relevant hashtags for a {platform} post.
Topic: {topic}
Post:
{caption[:600]}
Rules: mix broad and specific hashtags, no spaces inside a hashtag, no duplicates.
Reply with only the hashtags separated by spaces, each starting with #.
"""


def script_prompt(topic, platform, tone, angle, audience, facts, memory_hint, seconds, max_words,
                  feedback="", previous=""):
    return f"""TASK: REEL_SCRIPT
Write a {seconds}-second short video script for {platform}.
Topic: {topic}
Tone: {tone}
Chosen angle: {angle['title']} - {angle['description']}
Target audience: {audience}
{_facts(facts)}{_memory(memory_hint)}
Rules: exactly 4 or 5 scenes (never more than 5). Each scene has a visual suggestion and a voiceover line.
The spoken voiceover must total {max_words} words or fewer. The last scene is a closing line with a call to action.
{tone_guide(tone)}{NO_PLACEHOLDERS} {NO_INVENTING}
{no_facts_rule(facts)}{_fix(feedback, previous)}
Answer in exactly this format:
HOOK: <the opening line spoken in the first 3 seconds>
SCENE 1 (0-5s)
Visual: <what is on screen>
Voiceover: <what is said>
SCENE 2 (...)
...
"""


def title_prompt(topic, platform, tone, angle, facts="", feedback="", previous=""):
    return f"""TASK: TITLE_THUMBNAIL
Create a catchy title and thumbnail text for a {platform} video or post.
Topic: {topic}
Tone: {tone}
Angle: {angle['title']} - {angle['description']}
{_facts(facts)}{NO_PLACEHOLDERS}{_fix(feedback, previous)}
Answer in exactly this format:
TITLE: <title, 12 words or fewer>
THUMBNAIL TEXT: <3 to 5 words>
"""


def review_prompt(platform, tone, content_text):
    return f"""TASK: REVIEW
You are a strict social media editor. Review this {platform} content written in a "{tone}" tone.
{content_text}

Be strict. For a Funny, Humorous or Meme tone, set tone_suitable and hook_strong to false unless there is a clear joke or punchline. If the content invents personal events that the user did not provide, mention it in the comments.
Check: Is the hook strong and specific? Is the content clear? Is the tone suitable? Are the hashtags relevant? Is it ready to post on {platform}?
Reply with ONLY a JSON object using these keys:
{{"hook_strong": true or false, "clear": true or false, "tone_suitable": true or false,
 "hashtags_relevant": true or false, "platform_ready": true or false,
 "comments": "2 or 3 sentences of honest feedback",
 "suggestions": ["short suggestion 1", "short suggestion 2", "short suggestion 3"]}}
"""
