"""Run the 10 required test cases and write tests/test_cases.md and tests/test_results.json.

    python tests/run_tests.py                 # run all cases that have not succeeded yet (safe to re-run)
    python tests/run_tests.py --all           # run all 10 again from scratch
    python tests/run_tests.py --only 1,3      # run only these cases (results of the others are kept)
    python tests/run_tests.py --model llama3.2:3b
    python tests/run_tests.py --mock          # dry run with a fake model, writes nothing to outputs/ or tests/

Results are merged between runs, so if Ollama stops half way you can simply run the command again and it
continues with the cases that are still missing. After a real run, open tests/test_cases.md and fill in the
'Useful?' column yourself after reading each output.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from app import tools                              # noqa: E402
from app.agent import TrendPilotAgent              # noqa: E402
from app.memory import MemoryStore                 # noqa: E402

RESULTS_JSON = HERE / "test_results.json"
RESULTS_MD = HERE / "test_cases.md"

# (topic, platform, tone, output_type, expected output, optional real facts)
CASES = [
    ("YOLOv8 helmet detection", "LinkedIn", "Professional", "Post", "Post + hashtags",
     "Dataset of 152 images, 3 classes (helmet, no-helmet, person). Test set of 16 images. "
     "mAP@0.5 of 0.735 on the test set."),
    ("AI internship experience", "LinkedIn", "Motivational", "Post", "Post", ""),
    ("Python learning journey", "Instagram Reels", "Funny", "Reel script", "Reel script", ""),
    ("Machine learning project", "X / Twitter", "Short and catchy", "Post", "Short post", ""),
    ("Data annotation struggles", "LinkedIn", "Humorous", "Post", "Post", ""),
    ("Model failed in production", "Instagram Reels", "Meme style", "Reel script", "Reel script", ""),
    ("Final year project", "LinkedIn", "Professional", "Post", "Portfolio post", ""),
    ("Computer vision project", "YouTube Shorts", "Exciting", "Reel script", "Video script", ""),
    ("Debugging FastAPI", "X / Twitter", "Funny", "Post", "Short post", ""),
    ("Open-source contribution", "LinkedIn", "Inspirational", "Post", "Post", ""),
]


def auto_checks(r):
    """Quick automatic signals. They do NOT replace your own judgement of usefulness."""
    notes = []
    rv = r.get("review", {})
    for c in rv.get("checks", []):
        if not c["passed"]:
            notes.append(f"FAILED: {c['name']} ({c['note']})")
    if not rv.get("llm_review_parsed", True):
        notes.append("reviewer JSON could not be parsed")
    if r.get("revised"):
        notes.append("revised once: " + ", ".join(r.get("revised_parts", [])))
    for fix in r.get("auto_fixes", []):
        notes.append("automatic fix: " + fix)
    return notes


def load_results():
    if RESULTS_JSON.exists():
        try:
            return {r["no"]: r for r in json.loads(RESULTS_JSON.read_text(encoding="utf-8"))}
        except (json.JSONDecodeError, KeyError):
            pass
    return {}


def write_results(results, model_name):
    ordered = [results[n] for n in sorted(results)]
    RESULTS_JSON.write_text(json.dumps(ordered, indent=2, ensure_ascii=False), encoding="utf-8")

    md = ["# Test cases and results", "",
          f"Model: `{model_name}`. Run with `python tests/run_tests.py`. "
          "**Fill in the 'Useful?' column yourself** after reading each saved output.", "",
          "| # | Topic | Platform | Tone | Expected output | Tools used | Saved file | Auto notes | Useful? |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n, (topic, platform, tone, _otype, expected, _facts) in enumerate(CASES, 1):
        r = results.get(n)
        if r is None:
            md.append(f"| {n} | {topic} | {platform} | {tone} | {expected} | (not run yet) | - | - | - |")
        elif r["ok"]:
            used = ", ".join(dict.fromkeys(r["tools_used"]))
            notes = "; ".join(r["auto_notes"]) or "none"
            md.append(f"| {n} | {topic} | {platform} | {tone} | {expected} | {used} | `{r['saved_file']}` | "
                      f"{notes} | (Yes / No) |")
        else:
            md.append(f"| {n} | {topic} | {platform} | {tone} | {expected} | (failed) | - | {r['error']} | No |")
    md += ["", "## Full outputs", ""]
    for n in sorted(results):
        r = results[n]
        md += [f"### Test {n}: {r['topic']} ({r['platform']}, {r['tone']})", ""]
        if not r["ok"]:
            md += [f"Failed: {r['error']}", ""]
            continue
        md += [f"**Input prompt:** topic = {r['topic']}; platform = {r['platform']}; tone = {r['tone']}; "
               f"output type = {r['output_type']}" + (f"; facts = {r['facts']}" if r["facts"] else ""), "",
               f"**Hook:** {r['hook']}", ""]
        if r["caption"]:
            md += ["**Caption:**", "", r["caption"], ""]
        if r["hashtags"]:
            md += [f"**Hashtags:** {' '.join(r['hashtags'])}", ""]
        if r["reel_script"]:
            md += ["**Script:**", "", "```text", r["reel_script"], "```", ""]
        if r.get("title"):
            md += [f"**Title:** {r['title']}", ""]
        md += [f"**Review:** {r['review_comments']}", "", f"**Saved file:** `{r['saved_file']}`  ", 
               f"**Time:** {r['seconds']} s", ""]
    RESULTS_MD.write_text("\n".join(md), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="comma-separated case numbers, e.g. 1,3,5")
    ap.add_argument("--all", action="store_true", help="run all cases again, even those that already succeeded")
    ap.add_argument("--model", default=None)
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()

    if args.mock:
        from fake_llm import FakeLLM
        tmp = tempfile.mkdtemp()
        llm, root = FakeLLM(), Path(tmp)
        results = {}
        print(f"MOCK run (fake model). Files go to {tmp}; nothing is written to outputs/ or tests/.")
    else:
        model = args.model or tools.DEFAULT_MODEL
        ok, msg = tools.check_ollama(model)
        print(msg)
        if not ok:
            sys.exit(1)
        llm, root = tools.make_llm(model), ROOT
        results = load_results()

    if args.only:
        chosen = [int(x) for x in args.only.split(",")]
    elif args.all:
        chosen = list(range(1, len(CASES) + 1))
    else:
        chosen = [n for n in range(1, len(CASES) + 1) if not results.get(n, {}).get("ok")]
    if not chosen:
        print("All 10 cases already succeeded. Use --all to run them again.")
        if not args.mock:
            write_results(results, llm.model)
        return
    print(f"Cases to run: {chosen}")

    memory = MemoryStore(root / "outputs" / "saved_results" / "memory.json")
    agent = TrendPilotAgent(llm=llm, memory=memory, log_fn=lambda m: None, root=root)

    stopped_early = False
    for n in chosen:
        topic, platform, tone, output_type, expected, facts = CASES[n - 1]
        print(f"\n[{n}/{len(CASES)}] {topic} | {platform} | {tone} | {output_type}", flush=True)
        try:
            r = agent.run(topic, platform, tone, output_type, facts)
            rec = {"no": n, "topic": topic, "platform": platform, "tone": tone, "output_type": output_type,
                   "expected": expected, "facts": facts, "ok": True,
                   "tools_used": [t["tool"] for t in r["tool_calls"]],
                   "hook": r.get("hook", ""), "caption": r.get("caption", ""), "hashtags": r.get("hashtags", []),
                   "reel_script": r.get("reel_script", ""), "title": r.get("title", ""),
                   "review_comments": r["review"].get("comments", ""),
                   "saved_file": r["saved_file"], "seconds": r["elapsed_seconds"],
                   "auto_notes": auto_checks(r), "revised_parts": r.get("revised_parts", [])}
            print(f"    saved: {r['saved_file']}  ({r['elapsed_seconds']} s)")
            for note in rec["auto_notes"]:
                print(f"    note: {note}")
        except tools.OllamaUnreachable as exc:
            print(f"\n    STOPPED: {exc}")
            stopped_early = True
            break            # no point trying the remaining cases while Ollama is down
        except Exception as exc:            # one bad case should not stop the rest
            rec = {"no": n, "topic": topic, "platform": platform, "tone": tone, "output_type": output_type,
                   "expected": expected, "facts": facts, "ok": False, "error": str(exc)}
            print(f"    FAILED: {exc}")
        results[n] = rec
        if not args.mock:
            write_results(results, llm.model)       # save after every case so nothing is lost

    done = sum(1 for r in results.values() if r["ok"])
    if args.mock:
        print(f"\nDry run finished: {done}/{len(chosen)} cases ran.")
        return
    print(f"\n{done}/{len(CASES)} cases have succeeded so far. Results are in tests/test_cases.md "
          "and tests/test_results.json.")
    if stopped_early:
        print("Ollama stopped. Start it again ('sudo systemctl start ollama'), then run the same command: "
              "it continues with the missing cases.")
        sys.exit(1)
    print("Now open tests/test_cases.md and fill in the 'Useful?' column.")


if __name__ == "__main__":
    main()
