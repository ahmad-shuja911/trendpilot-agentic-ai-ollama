"""Agent tools for TrendPilot.

Tools that need the language model take an `llm` callable as their first argument:
    llm(prompt: str, temperature: float = 0.7, max_tokens: int = 600) -> str
The default llm talks to a local Ollama server. Tests pass in a fake llm instead.
"""
import json
import os
import re
import time
from datetime import datetime
from pathlib import Path

import requests

from . import prompts as P

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "gemma3:4b")


# ---------------------------------------------------------------------------
# Ollama connection
# ---------------------------------------------------------------------------
class OllamaError(RuntimeError):
    """Raised when the local Ollama server cannot answer."""


class OllamaUnreachable(OllamaError):
    """Raised when the Ollama server cannot be reached at all (it is not running)."""


OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "1200"))      # seconds per model call


def ask_ollama(prompt, temperature=0.7, max_tokens=600, model=None, system=P.SYSTEM_PROMPT, timeout=None):
    payload = {
        "model": model or DEFAULT_MODEL,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "options": {"temperature": temperature, "num_predict": max_tokens},
    }
    timeout = timeout or OLLAMA_TIMEOUT
    response, last_exc = None, None
    for wait in (0, 5, 15):          # retry a lost connection twice before giving up
        if wait:
            time.sleep(wait)
        try:
            response = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=timeout)
            break
        except requests.ReadTimeout as exc:
            raise OllamaError(f"Ollama took longer than {timeout} s to answer. Try a smaller model or a shorter request, "
                              "or raise the limit with OLLAMA_TIMEOUT.") from exc
        except requests.ConnectionError as exc:
            last_exc = exc
    if response is None:
        raise OllamaUnreachable(
            f"Cannot reach Ollama at {OLLAMA_URL}. Start it with 'sudo systemctl start ollama' "
            "(or 'ollama serve') and try again."
        ) from last_exc
    if response.status_code == 404:
        raise OllamaError(f"Model '{payload['model']}' is not installed. Run: ollama pull {payload['model']}")
    response.raise_for_status()
    text = response.json().get("response", "").strip()
    if not text:
        raise OllamaError("Ollama returned an empty answer.")
    return text


def make_llm(model=None):
    """Return an llm callable bound to one model name."""
    def llm(prompt, temperature=0.7, max_tokens=600):
        return ask_ollama(prompt, temperature=temperature, max_tokens=max_tokens, model=model)
    llm.model = model or DEFAULT_MODEL
    return llm


def check_ollama(model=None):
    """Return (ok, message). Used by the demos to give a friendly start-up check."""
    model = model or DEFAULT_MODEL
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        r.raise_for_status()
    except requests.RequestException:
        return False, f"Ollama is not running at {OLLAMA_URL}. Start it with 'ollama serve'."
    names = [m.get("name", "") for m in r.json().get("models", [])]
    if not any(n == model or n.startswith(model + ":") or n.split(":")[0] == model.split(":")[0] and n == model
               for n in names):
        installed = ", ".join(names) or "none"
        return False, f"Model '{model}' is not installed (installed: {installed}). Run: ollama pull {model}"
    return True, f"Ollama is running and model '{model}' is available."


# ---------------------------------------------------------------------------
# Parsing helpers (small models do not always follow the format perfectly)
# ---------------------------------------------------------------------------
def _clean(text):
    text = re.sub(r"^```[a-zA-Z]*\s*|```\s*$", "", text.strip(), flags=re.M)
    text = text.replace("**", "").replace("__", "")
    return text.strip()


def _field(text, label, stop_labels=()):
    """Return the text after 'LABEL:' up to the next stop label (or the end)."""
    stops = "|".join(re.escape(s) for s in stop_labels)
    end = rf"(?=\n\s*(?:{stops})\s*:|\Z)" if stops else r"(?=\Z)"
    m = re.search(rf"(?is){re.escape(label)}\s*:\s*(.*?){end}", text)
    return m.group(1).strip() if m else ""


def _unquote(s):
    return s.strip().strip('"').strip("'").strip("\u201c\u201d").strip()


def slugify(text, max_words=6):
    words = re.findall(r"[a-z0-9]+", text.lower())[:max_words]
    return "_".join(words) or "output"


def _json_from_text(text):
    """Pull the first JSON object out of a model answer. Returns a dict or None."""
    text = _clean(text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return None
    blob = text[start:end + 1]
    for candidate in (blob, re.sub(r",\s*([}\]])", r"\1", blob.replace("'", '"'))):
        try:
            data = json.loads(candidate)
            return data if isinstance(data, dict) else None
        except json.JSONDecodeError:
            continue
    return None


def _truthy(value, default=True):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in ("true", "yes", "y", "1")
    return default


# ---------------------------------------------------------------------------
# Tool: Goal Analyzer
# ---------------------------------------------------------------------------
def goal_analyzer(llm, topic, platform, tone, facts="", memory_hint=""):
    raw = _clean(llm(P.goal_prompt(topic, platform, tone, facts, memory_hint), temperature=0.4, max_tokens=250))
    audience = _field(raw, "AUDIENCE", ["GOAL", "KEY POINTS"])
    goal = _field(raw, "GOAL", ["KEY POINTS", "AUDIENCE"])
    points_text = _field(raw, "KEY POINTS", ["AUDIENCE", "GOAL"])
    points = [re.sub(r"^[-*\d.\s]+", "", ln).strip() for ln in points_text.splitlines() if ln.strip()]
    return {
        "audience": audience or f"people interested in {topic}",
        "goal": goal or f"get people to engage with a {platform} post about {topic}",
        "key_points": [p for p in points if p][:4],
        "parsed_ok": bool(audience and goal),
    }


# ---------------------------------------------------------------------------
# Tool 1: Trend Idea Generator (+ angle selector)
# ---------------------------------------------------------------------------
def trend_idea_generator(llm, topic, platform, tone, audience, goal, facts="", memory_hint=""):
    raw = _clean(llm(P.ideas_prompt(topic, platform, tone, audience, goal, facts, memory_hint),
                     temperature=0.9, max_tokens=450))
    angles = []
    for line in raw.splitlines():
        m = re.match(r"^\s*(?:\d+[.)]|[-*])\s*(.+)$", line)
        if not m:
            continue
        body = m.group(1).strip()
        parts = re.split(r"\s+[-\u2013\u2014:]\s+|:\s+", body, maxsplit=1)
        title = parts[0].strip(" *\"'")
        desc = parts[1].strip() if len(parts) > 1 else title
        if title:
            angles.append({"title": title, "description": desc})
    if not angles:   # fallback: use any non-empty lines
        angles = [{"title": ln.strip()[:60], "description": ln.strip()} for ln in raw.splitlines() if ln.strip()]
    if not angles:
        angles = [{"title": f"What I learned from {topic}", "description": f"A personal lesson from {topic}."}]
    return angles[:5]


def select_best_angle(llm, topic, platform, audience, angles):
    """The agent's decision step: ask the model to pick one angle. Falls back to the first."""
    if len(angles) == 1:
        return 0
    raw = llm(P.select_prompt(topic, platform, audience, angles), temperature=0.1, max_tokens=8)
    m = re.search(r"\d+", raw)
    if m and 1 <= int(m.group()) <= len(angles):
        return int(m.group()) - 1
    return 0


# ---------------------------------------------------------------------------
# Tool 3: Caption Writer
# ---------------------------------------------------------------------------
def _tidy(text):
    """Remove trailing spaces and collapse runs of blank lines."""
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _cut_at_sentence(text, max_chars):
    """Cut text to max_chars, ending at the last full sentence that fits."""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", cut)]
    return (cut[:ends[-1]] if ends else cut.rsplit(" ", 1)[0]).rstrip()


def trim_to_limit(text, max_chars):
    """Last resort for a caption that is still too long after one revision.
    Keeps the hook (first paragraph) and a closing question, drops paragraphs from the end of the middle."""
    if len(text) <= max_chars:
        return text
    paras = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    if len(paras) >= 3:
        first = paras[0]
        closing = paras[-1] if paras[-1].rstrip().endswith("?") else None
        middle = paras[1:-1] if closing else paras[1:]
        while middle and len("\n\n".join([first] + middle + ([closing] if closing else []))) > max_chars:
            middle.pop()
        result = "\n\n".join([first] + middle + ([closing] if closing else []))
        if len(result) <= max_chars:
            return result
    return _cut_at_sentence(text.strip(), max_chars)


def _strip_hashtag_lines(text):
    lines = [ln for ln in text.splitlines() if not re.fullmatch(r"\s*(#\w+\s*)+", ln)]
    return "\n".join(lines).strip()


def caption_writer(llm, topic, platform, tone, angle, audience, key_points,
                   facts="", memory_hint="", feedback="", previous=""):
    prompt = P.caption_prompt(topic, platform, tone, angle, audience, key_points, facts, memory_hint,
                              feedback=feedback, previous=previous)
    budget = min(500, int(P.PLATFORM_RULES[platform]["max_chars"] / 3) + 150)   # short posts need fewer tokens
    raw = _clean(llm(prompt, temperature=0.7, max_tokens=budget))
    hook = _unquote(_field(raw, "HOOK", ["CAPTION"]).splitlines()[0]) if _field(raw, "HOOK", ["CAPTION"]) else ""
    caption = _field(raw, "CAPTION", ["HASHTAGS"])
    if not caption:   # model ignored the format: treat everything as the caption
        caption = re.sub(r"(?im)^HOOK\s*:.*$", "", raw).strip()
    caption = _tidy(_strip_hashtag_lines(caption))
    if not hook:
        hook = _unquote(caption.splitlines()[0]) if caption else ""
    # on X the caption is the whole post, so the hook is simply its first sentence
    if platform == "X / Twitter" and caption and (not hook or hook.lower()[:30] not in caption.lower()):
        hook = re.split(r"(?<=[.!?])\s+", caption.strip(), maxsplit=1)[0]
    # make sure the caption actually opens with the hook (not needed for short X posts)
    if hook and platform != "X / Twitter" and hook.lower()[:30] not in caption.lower()[:len(hook) + 40]:
        caption = f"{hook}\n\n{caption}"
    return {"hook": hook, "caption": caption}


# ---------------------------------------------------------------------------
# Tool 2: Hashtag Generator
# ---------------------------------------------------------------------------
FALLBACK_TAGS = ["#AI", "#MachineLearning", "#Python", "#Tech", "#Learning", "#Innovation",
                 "#ArtificialIntelligence", "#Programming", "#Data", "#Career"]


def hashtag_generator(llm, topic, platform, caption):
    lo, hi = P.PLATFORM_RULES[platform]["hashtags"]
    raw = llm(P.hashtag_prompt(topic, platform, caption), temperature=0.4, max_tokens=80)
    tags = re.findall(r"#\w+", raw)
    if not tags:   # model returned plain words
        tags = ["#" + re.sub(r"\W", "", w) for w in re.split(r"[,\s]+", raw) if re.sub(r"\W", "", w)]
    seen, unique = set(), []
    for t in tags:
        if t.lower() not in seen:
            seen.add(t.lower())
            unique.append(t)
    topic_tags = ["#" + w.capitalize() for w in re.findall(r"[A-Za-z0-9]{4,}", topic)[:2]]
    for t in topic_tags + FALLBACK_TAGS:      # top up if the model gave too few
        if len(unique) >= lo:
            break
        if t.lower() not in seen:
            seen.add(t.lower())
            unique.append(t)
    return unique[:hi]


# ---------------------------------------------------------------------------
# Tool 4: Reel Script Generator
# ---------------------------------------------------------------------------
def voiceover_words(script):
    lines = re.findall(r"(?im)^\s*voice\s*over\s*:\s*(.+)$", script)
    return sum(len(re.findall(r"\b\w+\b", ln)) for ln in lines)


def reel_script_generator(llm, topic, platform, tone, angle, audience, facts="", memory_hint="",
                          feedback="", previous=""):
    seconds = P.PLATFORM_RULES[platform]["reel_seconds"]
    max_words = int(seconds * 2.6)
    raw = _clean(llm(P.script_prompt(topic, platform, tone, angle, audience, facts, memory_hint, seconds, max_words,
                                     feedback=feedback, previous=previous),
                     temperature=0.8, max_tokens=600))
    hook = _unquote(_field(raw, "HOOK", ["SCENE 1"]).splitlines()[0]) if _field(raw, "HOOK", ["SCENE 1"]) else ""
    return {"script": raw, "hook": hook, "seconds": seconds, "voiceover_words": voiceover_words(raw),
            "max_words": max_words}


# ---------------------------------------------------------------------------
# Tool 5: Title and Thumbnail Text Generator
# ---------------------------------------------------------------------------
def title_thumbnail_generator(llm, topic, platform, tone, angle, facts="", feedback="", previous=""):
    raw = _clean(llm(P.title_prompt(topic, platform, tone, angle, facts, feedback, previous),
                     temperature=0.8, max_tokens=80))
    title = _unquote(_field(raw, "TITLE", ["THUMBNAIL TEXT", "THUMBNAIL"]).splitlines()[0]) \
        if _field(raw, "TITLE", ["THUMBNAIL TEXT", "THUMBNAIL"]) else ""
    thumb = _field(raw, "THUMBNAIL TEXT", ["TITLE"])
    thumb = _unquote(thumb.splitlines()[0]) if thumb else ""
    if not title:
        title = _unquote(raw.splitlines()[0]) if raw else topic
    if not thumb:
        thumb = " ".join(title.split()[:4]).upper()
    return {"title": title, "thumbnail_text": thumb}


# ---------------------------------------------------------------------------
# Tool 7: Content Reviewer (LLM review + rule-based validation checks)
# ---------------------------------------------------------------------------
PLACEHOLDER_RE = re.compile(r"\[[^\]\n]{1,40}\]|<[^>\n]{1,40}>")
NUMBER_RE = re.compile(r"\d+(?:\.\d+)?%?")


def find_placeholders(text):
    """Return template leftovers such as [Company Name] or <link>."""
    return list(dict.fromkeys(PLACEHOLDER_RE.findall(text or "")))


def remove_placeholders(text):
    """Last resort: drop every sentence that still contains a placeholder."""
    cleaned_lines = []
    for line in (text or "").splitlines():
        if not find_placeholders(line):
            cleaned_lines.append(line)
            continue
        sentences = re.split(r"(?<=[.!?])\s+", line)
        kept = [x for x in sentences if not find_placeholders(x)]
        if kept:
            cleaned_lines.append(" ".join(kept))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned_lines)).strip()


def find_unsupported_numbers(text, allowed_text):
    """Percentages and decimals in `text` that do not appear in the facts or topic the user gave."""
    allowed = set(NUMBER_RE.findall(allowed_text or ""))
    bad = []
    for tok in NUMBER_RE.findall(text or ""):
        risky = "%" in tok or "." in tok
        if risky and tok not in allowed and tok.rstrip("%") not in allowed and tok not in bad:
            bad.append(tok)
    return bad


def _text_fields(result):
    """The generated text, grouped by the field that would have to be rewritten to fix it."""
    return {
        "caption": " ".join(filter(None, [result.get("hook"), result.get("caption")])),
        "script": result.get("reel_script", ""),
        "title": " ".join(filter(None, [result.get("title"), result.get("thumbnail_text")])),
    }


def run_checks(result, platform):
    """Rule-based validation. Returns a list of {name, passed, note, blocking, field}."""
    rules = P.PLATFORM_RULES[platform]
    checks = []
    caption = result.get("caption")
    if caption:
        n = len(caption)
        checks.append({"name": f"Caption within {rules['max_chars']} characters", "passed": n <= rules["max_chars"],
                       "note": f"{n} characters", "blocking": True, "field": "caption"})
        words = len(result.get("hook", "").split())
        checks.append({"name": "Hook between 3 and 25 words", "passed": 3 <= words <= 25,
                       "note": f"{words} words", "blocking": True, "field": "caption"})
    tags = result.get("hashtags")
    if tags is not None:
        lo, hi = rules["hashtags"]
        checks.append({"name": f"{lo} to {hi} hashtags", "passed": lo <= len(tags) <= hi,
                       "note": f"{len(tags)} hashtags", "blocking": False, "field": "caption"})
    if result.get("reel_script"):
        words, limit = result.get("script_words", 0), result.get("script_word_limit", 0)
        checks.append({"name": f"Voiceover fits {rules['reel_seconds']} seconds", "passed": words <= limit,
                       "note": f"{words} spoken words (limit {limit})", "blocking": False, "field": "script"})
        scenes = len(re.findall(r"(?im)^\s*scene\s*\d+", result["reel_script"]))
        checks.append({"name": "Script has 4 to 5 scenes", "passed": 4 <= scenes <= 5,
                       "note": f"{scenes} scenes", "blocking": True, "field": "script"})

    # checks that apply to every generated text field
    fields = {k: v for k, v in _text_fields(result).items() if v}
    given = f"{result.get('facts', '')} {result.get('topic', '')}"
    for field, text in fields.items():
        found = find_placeholders(text)
        checks.append({"name": f"No [placeholders] in the {field}", "passed": not found,
                       "note": "found " + ", ".join(found) if found else "ok", "blocking": True, "field": field})
        bad_numbers = find_unsupported_numbers(text, given)
        claims_accuracy = bool(re.search(r"\baccura", text, re.I)) and not re.search(r"accura", given, re.I)
        problems = []
        if bad_numbers:
            problems.append("numbers not in the facts: " + ", ".join(bad_numbers))
        if claims_accuracy:
            problems.append("claims 'accuracy' but the facts do not mention it")
        checks.append({"name": f"Numbers and metrics match the facts ({field})", "passed": not problems,
                       "note": "; ".join(problems) if problems else "ok", "blocking": True, "field": field})
    return checks


def collect_failures(result, review):
    """Group the problems by the field that must be rewritten: {'caption': [reasons], ...}."""
    failing = {}
    for c in review["checks"]:
        if c["blocking"] and not c["passed"]:
            failing.setdefault(c["field"], []).append(f"{c['name']} failed ({c['note']})")
    if result.get("caption"):
        if not review["hook_strong"]:
            failing.setdefault("caption", []).append("the hook is not strong or specific enough")
        if not review["clear"]:
            failing.setdefault("caption", []).append("the content is not clear enough")
    # the tone problem belongs to whatever text exists (the caption first, else the video script)
    target = "caption" if result.get("caption") else "script" if result.get("reel_script") else None
    if target and not review.get("tone_suitable", True):
        failing.setdefault(target, []).append(f"the tone does not match the requested '{result.get('tone', '')}' tone")
    return failing


def content_reviewer(llm, result, platform, tone):
    parts = []
    if result.get("hook"):
        parts.append(f"Hook: {result['hook']}")
    if result.get("caption"):
        parts.append(f"Caption:\n{result['caption']}")
    if result.get("hashtags"):
        parts.append("Hashtags: " + " ".join(result["hashtags"]))
    if result.get("reel_script"):
        parts.append(f"Video script:\n{result['reel_script'][:900]}")
    raw = llm(P.review_prompt(platform, tone, "\n\n".join(parts)), temperature=0.2, max_tokens=350)
    data = _json_from_text(raw)
    parse_ok = data is not None
    data = data or {}
    review = {
        "hook_strong": _truthy(data.get("hook_strong")),
        "clear": _truthy(data.get("clear")),
        "tone_suitable": _truthy(data.get("tone_suitable")),
        "hashtags_relevant": _truthy(data.get("hashtags_relevant")),
        "platform_ready": _truthy(data.get("platform_ready")),
        "comments": str(data.get("comments") or ("" if parse_ok else _clean(raw)[:400])),
        "suggestions": [str(s) for s in (data.get("suggestions") or []) if str(s).strip()][:4],
        "llm_review_parsed": parse_ok,
    }
    review["checks"] = run_checks(result, platform)
    review["failing"] = collect_failures(result, review)
    review["needs_revision"] = bool(review["failing"])
    review["revision_reasons"] = "; ".join(r for rs in review["failing"].values() for r in rs)
    return review


# ---------------------------------------------------------------------------
# Tool 6: File Saver (mandatory)
# ---------------------------------------------------------------------------
def render_post_markdown(r):
    lines = [f"# {r.get('title') or r['topic']}", "",
             f"**Platform:** {r['platform']}  ", f"**Tone:** {r['tone']}", ""]
    if r.get("hook"):
        lines += ["## Hook", r["hook"], ""]
    if r.get("caption"):
        lines += ["## Caption", r["caption"], ""]
    if r.get("hashtags"):
        lines += ["## Hashtags", " ".join(r["hashtags"]), ""]
    if r.get("thumbnail_text"):
        lines += ["## Thumbnail text", r["thumbnail_text"], ""]
    if r.get("notice"):
        lines += [f"> Note: {r['notice']}", ""]
    return "\n".join(lines)


def render_script_markdown(r):
    lines = [f"# Video script: {r.get('title') or r['topic']}", "",
             f"**Platform:** {r['platform']}  ", f"**Tone:** {r['tone']}", "",
             r["reel_script"], ""]
    if r.get("notice"):
        lines += [f"> Note: {r['notice']}", ""]
    return "\n".join(lines)


def render_full_markdown(r):
    lines = [f"# TrendPilot result: {r['topic']}", "",
             f"- **Platform:** {r['platform']}", f"- **Tone:** {r['tone']}",
             f"- **Output type:** {r['output_type']}", f"- **Model:** {r.get('model', '')}", ""]
    idea = r.get("content_idea")
    if idea:
        lines += ["## Content idea", f"{idea['title']}: {idea['description']}", ""]
    if r.get("audience"):
        lines += ["## Target audience", r["audience"], ""]
    if r.get("hook"):
        lines += ["## Hook", r["hook"], ""]
    if r.get("caption"):
        lines += ["## Caption", r["caption"], ""]
    if r.get("hashtags"):
        lines += ["## Hashtags", " ".join(r["hashtags"]), ""]
    if r.get("reel_script"):
        lines += ["## Video / reel script", r["reel_script"], ""]
    if r.get("title"):
        lines += ["## Suggested title", r["title"], ""]
    if r.get("thumbnail_text"):
        lines += ["## Suggested thumbnail text", r["thumbnail_text"], ""]
    if r.get("notice"):
        lines += ["## Note", r["notice"], ""]
    rv = r.get("review")
    if rv:
        lines += ["## Review comments", rv.get("comments") or "(no comments)", ""]
        if rv.get("suggestions"):
            lines += ["### Improvement suggestions"] + [f"- {s}" for s in rv["suggestions"]] + [""]
        lines += ["### Validation checks"]
        lines += [f"- [{'x' if c['passed'] else ' '}] {c['name']} ({c['note']})" for c in rv.get("checks", [])]
        lines += [""]
    if r.get("saved_files"):
        lines += ["## Saved files"] + [f"- {k}: `{v}`" for k, v in r["saved_files"].items()] + [""]
    return "\n".join(lines)


def file_saver(result, root):
    """Save the final result. Writes a post file, a script file, and a full .md + .json result."""
    root = Path(root)
    base = f"{slugify(result['topic'])}_{slugify(result['platform'], 3)}"

    def build(stamp):
        t = {}
        if result.get("caption"):
            t["post"] = root / "outputs" / "generated_posts" / f"{base}_post_{stamp}.md"
        if result.get("reel_script"):
            t["script"] = root / "outputs" / "generated_scripts" / f"{base}_script_{stamp}.md"
        t["result_md"] = root / "outputs" / "saved_results" / f"{base}_{stamp}.md"
        t["result_json"] = root / "outputs" / "saved_results" / f"{base}_{stamp}.json"
        return t

    stamp0 = datetime.now().strftime("%Y%m%d_%H%M%S")
    stamp, n = stamp0, 1
    targets = build(stamp)
    while any(p.exists() for p in targets.values()):      # never overwrite an earlier output
        n += 1
        stamp = f"{stamp0}_{n}"
        targets = build(stamp)

    rel = {k: p.relative_to(root).as_posix() for k, p in targets.items()}
    result["saved_files"] = rel
    result["saved_file"] = rel.get("post") or rel.get("script") or rel["result_md"]

    for p in targets.values():
        p.parent.mkdir(parents=True, exist_ok=True)
    if "post" in targets:
        targets["post"].write_text(render_post_markdown(result), encoding="utf-8")
    if "script" in targets:
        targets["script"].write_text(render_script_markdown(result), encoding="utf-8")
    targets["result_md"].write_text(render_full_markdown(result), encoding="utf-8")
    targets["result_json"].write_text(json.dumps(result, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    return rel
