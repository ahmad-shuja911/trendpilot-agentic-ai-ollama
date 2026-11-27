"""TrendPilot agent: plans, calls tools, reviews its own output, improves it, saves it.

Workflow
    user input -> understand goal -> plan -> recall memory -> generate angles -> pick the best angle
    -> write content with tools -> review -> (revise once if needed) -> save file -> update memory
"""
import re
import time
from datetime import datetime
from pathlib import Path

from . import prompts as P
from . import tools
from .memory import MemoryStore

ROOT = Path(__file__).resolve().parent.parent


class TrendPilotAgent:
    def __init__(self, llm=None, memory=None, log_fn=print, root=ROOT):
        self.llm = llm or tools.make_llm()
        self.root = Path(root)
        self.memory = memory or MemoryStore(self.root / "outputs" / "saved_results" / "memory.json")
        self.log = log_fn
        self.tool_calls = []

    # ------------------------------------------------------------------ helpers
    def _call(self, label, fn, *args, **kwargs):
        """Run one tool, print/log '[Tool Called]: <name>' and record how long it took."""
        self.log(f"[Tool Called]: {label}")
        start = time.time()
        try:
            out = fn(*args, **kwargs)
        except Exception as exc:
            self.tool_calls.append({"tool": label, "seconds": round(time.time() - start, 1), "ok": False,
                                    "error": str(exc)})
            raise
        self.tool_calls.append({"tool": label, "seconds": round(time.time() - start, 1), "ok": True})
        return out

    def _try_revision(self, label, fn, *args, **kwargs):
        """A revision is an improvement, not a must: if the model times out, keep the first draft."""
        try:
            return self._call(label, fn, *args, **kwargs)
        except tools.OllamaUnreachable:
            raise
        except tools.OllamaError as exc:
            self.log(f"[Agent Decision]: {label} failed ({exc}). Keeping the first draft.")
            return None

    @staticmethod
    def wants(output_type):
        t = (output_type or "").lower()
        full = "full" in t
        return {
            "post": full or "post" in t,
            "script": full or "reel" in t or "script" in t or "video" in t,
            "title": full or "reel" in t or "script" in t or "video" in t,
        }

    def make_plan(self, topic, platform, output_type):
        w = self.wants(output_type)
        plan = ["Understand the topic, audience and goal",
                "Recall previous work from memory",
                f"Generate 5 content angles for {platform}",
                "Select the best angle"]
        if w["post"]:
            plan += ["Write the caption and hook", "Generate hashtags"]
        if w["script"]:
            plan.append("Write a short video script")
        if w["title"]:
            plan.append("Generate a title and thumbnail text")
        plan += ["Review the output and improve it if needed", "Save the final result to a file",
                 "Update memory"]
        return plan

    # ------------------------------------------------------------------ main entry
    def run(self, topic, platform, tone, output_type, facts=""):
        topic = topic.strip()
        if not topic:
            raise ValueError("Please enter a topic.")
        if platform not in P.PLATFORM_RULES:
            raise ValueError(f"Unknown platform '{platform}'. Choose from: {', '.join(P.PLATFORMS)}")
        started = time.time()
        self.tool_calls = []
        want = self.wants(output_type)

        # 1-2. understand + plan
        plan = self.make_plan(topic, platform, output_type)
        self.log("Plan:")
        for i, step in enumerate(plan, 1):
            self.log(f"  {i}. {step}")

        # 3. memory (recall)
        hint = self._call("Memory Tool (recall)", self.memory.summary_for_prompt, platform)

        # 4. goal + angles + decision
        goal = self._call("Goal Analyzer", tools.goal_analyzer, self.llm, topic, platform, tone, facts, hint)
        angles = self._call("Trend Idea Generator", tools.trend_idea_generator, self.llm, topic, platform, tone,
                            goal["audience"], goal["goal"], facts, hint)
        idx = self._call("Angle Selector", tools.select_best_angle, self.llm, topic, platform,
                         goal["audience"], angles)
        angle = angles[idx]
        self.log(f"[Agent Decision]: chose angle {idx + 1}: {angle['title']}")

        result = {
            "topic": topic, "platform": platform, "tone": tone, "output_type": output_type, "facts": facts,
            "model": getattr(self.llm, "model", "unknown"),
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "plan": plan, "audience": goal["audience"], "goal": goal["goal"], "key_points": goal["key_points"],
            "angles": angles, "content_idea": angle,
        }
        if not facts.strip():
            result["notice"] = ("No facts were provided, so any example or story in this text was written by the "
                                "model. Replace it with your real details before posting.")

        # 5. content tools
        if want["post"]:
            cap = self._call("Caption Writer", tools.caption_writer, self.llm, topic, platform, tone, angle,
                             goal["audience"], goal["key_points"], facts, hint)
            result.update(cap)
            result["hashtags"] = self._call("Hashtag Generator", tools.hashtag_generator, self.llm, topic,
                                            platform, result["caption"])
        if want["script"]:
            s = self._call("Reel Script Generator", tools.reel_script_generator, self.llm, topic, platform,
                           tone, angle, goal["audience"], facts, hint)
            result["reel_script"] = s["script"]
            result["script_words"] = s["voiceover_words"]
            result["script_word_limit"] = s["max_words"]
            result["script_seconds"] = s["seconds"]
            if not result.get("hook"):
                result["hook"] = s["hook"]
        if want["title"]:
            result.update(self._call("Title and Thumbnail Generator", tools.title_thumbnail_generator, self.llm,
                                     topic, platform, tone, angle, facts))

        # 6. review + improve (each faulty part is rewritten at most once)
        review = self._call("Content Reviewer", tools.content_reviewer, self.llm, result, platform, tone)
        result["revised"] = False
        result["revised_parts"] = []
        if review["needs_revision"]:
            self.log(f"[Agent Decision]: review found problems ({review['revision_reasons']}). Revising once.")
            for field, reasons in review["failing"].items():
                feedback = "; ".join(reasons)
                if field == "caption" and want["post"]:
                    if review.get("comments"):
                        feedback += ". " + review["comments"]
                    before = result["caption"]
                    new = self._try_revision("Caption Writer (revision)", tools.caption_writer, self.llm, topic, platform,
                                     tone, angle, goal["audience"], goal["key_points"], facts, hint,
                                     feedback=feedback, previous=before)
                    if new is None:
                        result.setdefault("auto_fixes", []).append("caption revision skipped after an Ollama error")
                    elif new["caption"].strip():
                        result.update(new)
                        result["caption_before_revision"] = before
                        result["revised_parts"].append("caption")
                elif field == "script" and want["script"]:
                    before = result["reel_script"]
                    new = self._try_revision("Reel Script Generator (revision)", tools.reel_script_generator, self.llm,
                                     topic, platform, tone, angle, goal["audience"], facts, hint,
                                     feedback=feedback, previous=before)
                    if new is None:
                        result.setdefault("auto_fixes", []).append("script revision skipped after an Ollama error")
                        continue
                    result["reel_script"] = new["script"]
                    result["script_words"] = new["voiceover_words"]
                    result["script_word_limit"] = new["max_words"]
                    result["revised_parts"].append("script")
                elif field == "title" and want["title"]:
                    before = f"{result.get('title', '')} / {result.get('thumbnail_text', '')}"
                    new = self._try_revision("Title and Thumbnail Generator (revision)", tools.title_thumbnail_generator,
                                     self.llm, topic, platform, tone, angle, facts, feedback, before)
                    if new is None:
                        result.setdefault("auto_fixes", []).append("title revision skipped after an Ollama error")
                        continue
                    result.update(new)
                    result["revised_parts"].append("title")
            result["revised"] = bool(result["revised_parts"])

            # last resort: if a placeholder survived the revision, cut out the sentence that contains it
            for key in ("caption", "reel_script"):
                if result.get(key) and tools.find_placeholders(result[key]):
                    result[key] = tools.remove_placeholders(result[key])
                    result.setdefault("auto_fixes", []).append(f"removed placeholder sentences from the {key}")
                    self.log(f"[Agent Decision]: placeholder survived the revision, removed it from the {key}")
            for key in ("title", "thumbnail_text"):
                if result.get(key) and tools.find_placeholders(result[key]):
                    result[key] = re.sub(tools.PLACEHOLDER_RE, "", result[key]).strip()
                    result.setdefault("auto_fixes", []).append(f"removed a placeholder from the {key}")

            limit = P.PLATFORM_RULES[platform]["max_chars"]
            if result.get("caption") and len(result["caption"]) > limit:
                result["caption"] = tools.trim_to_limit(result["caption"], limit)
                result.setdefault("auto_fixes", []).append(f"shortened the caption to fit {limit} characters")
                self.log(f"[Agent Decision]: caption still too long after revision, shortened to fit {limit} characters")

            review["checks"] = tools.run_checks(result, platform)
            review["failing"] = tools.collect_failures(result, {**review, "hook_strong": True, "clear": True})
            review["needs_revision"] = bool(review["failing"])
        result["review"] = review

        # 7. save + remember
        self._call("File Saver", tools.file_saver, result, self.root)
        self.log(f"[Saved]: {result['saved_file']}")
        self._call("Memory Tool (store)", self.memory.add, {
            "topic": topic, "platform": platform, "tone": tone, "output_type": output_type,
            "angle": angle["title"], "hook": result.get("hook", ""), "saved_file": result["saved_file"],
        })

        result["tool_calls"] = list(self.tool_calls)
        result["elapsed_seconds"] = round(time.time() - started, 1)
        # keep the JSON on disk in sync with the final tool-call list
        try:
            import json
            (self.root / result["saved_files"]["result_json"]).write_text(
                json.dumps(result, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
        except OSError:
            pass
        return result


def format_console(result):
    """Plain-text version of the final output, in the layout used by the assignment."""
    L = []
    add = lambda label, value: L.append(f"{label}\n{value}\n") if value else None
    L += [f"Topic: {result['topic']}", f"Platform: {result['platform']}", f"Tone: {result['tone']}", ""]
    idea = result.get("content_idea")
    if idea:
        add("Content Idea:", f"{idea['title']} - {idea['description']}")
    add("Target Audience:", result.get("audience"))
    add("Hook:", result.get("hook"))
    add(f"{result['platform']} Caption:", result.get("caption"))
    if result.get("hashtags"):
        add("Hashtags:", " ".join(result["hashtags"]))
    add("Reel Script:", result.get("reel_script"))
    add("Suggested Title:", result.get("title"))
    add("Thumbnail Text:", result.get("thumbnail_text"))
    rv = result.get("review")
    if rv:
        text = rv.get("comments", "")
        if rv.get("suggestions"):
            text += "\nSuggestions:\n" + "\n".join(f"- {s}" for s in rv["suggestions"])
        failed = [c for c in rv.get("checks", []) if not c["passed"]]
        if failed:
            text += "\nChecks not passed:\n" + "\n".join(f"- {c['name']} ({c['note']})" for c in failed)
        if result.get("revised"):
            text += "\n(Revised once after review: " + ", ".join(result.get("revised_parts", [])) + ".)"
        for fix in result.get("auto_fixes", []):
            text += f"\n(Automatic fix: {fix}.)"
        add("Review:", text.strip())
    add("Note:", result.get("notice"))
    add("Saved File:", result.get("saved_file"))
    return "\n".join(L)
