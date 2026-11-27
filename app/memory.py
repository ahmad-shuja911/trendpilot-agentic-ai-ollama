"""Simple JSON memory for TrendPilot.

Stores previous topics, platforms, tones, hooks and saved file paths so the agent can
(1) avoid repeating itself and (2) suggest the user's usual settings.
"""
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path


class MemoryStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    # ---------- storage ----------
    def _load(self):
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self, entries):
        # write to a temp file first so a crash cannot corrupt the memory file
        fd, tmp = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.path)

    # ---------- API ----------
    def add(self, entry: dict) -> dict:
        entries = self._load()
        entry = dict(entry)
        entry["id"] = len(entries) + 1
        entry["timestamp"] = datetime.now().isoformat(timespec="seconds")
        entries.append(entry)
        self._save(entries)
        return entry

    def recent(self, n=5):
        return self._load()[-n:]

    def all(self):
        return self._load()

    def clear(self):
        self._save([])

    def preferences(self) -> dict:
        """The user's most recent settings, used as defaults in the demo."""
        entries = self._load()
        if not entries:
            return {}
        last = entries[-1]
        return {"platform": last.get("platform"), "tone": last.get("tone"),
                "output_type": last.get("output_type")}

    def summary_for_prompt(self, platform=None, n=3) -> str:
        """A short text the agent adds to its prompts so new content differs from old content."""
        entries = self._load()
        if platform:
            same = [e for e in entries if e.get("platform") == platform]
            entries = same or entries
        entries = entries[-n:]
        if not entries:
            return ""
        lines = ["Memory of the user's previous content (do not repeat these topics, hooks or angles):"]
        for e in entries:
            bit = f"- Topic: {e.get('topic', '?')} | Platform: {e.get('platform', '?')} | Tone: {e.get('tone', '?')}"
            if e.get("angle"):
                bit += f" | Angle: {e['angle']}"
            if e.get("hook"):
                bit += f" | Hook: {e['hook']}"
            lines.append(bit)
        return "\n".join(lines)
