"""TrendPilot CLI demo.

Interactive:   python demo.py
One-shot:      python demo.py --topic "YOLOv8 helmet detection project" --platform LinkedIn \
                              --tone "Professional but exciting" --output-type "Post + Reel script"
History:       python demo.py --history
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import prompts as P                      # noqa: E402
from app import tools                             # noqa: E402
from app.agent import TrendPilotAgent, format_console   # noqa: E402
from app.memory import MemoryStore                # noqa: E402


def choose(title, options, default=None):
    print(f"\n{title}")
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}" + ("  (default)" if opt == default else ""))
    while True:
        raw = input("Enter a number: ").strip()
        if not raw and default:
            return default
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print("Please enter a number from the list.")


def show_history():
    entries = MemoryStore(Path(__file__).resolve().parent / "outputs" / "saved_results" / "memory.json").all()
    if not entries:
        print("Memory is empty.")
        return
    for e in entries[-10:]:
        print(f"#{e['id']} {e['timestamp']} | {e['platform']} | {e['tone']} | {e['topic']}\n    -> {e.get('saved_file')}")


def main():
    ap = argparse.ArgumentParser(description="TrendPilot: local agentic AI for viral content ideas")
    ap.add_argument("--topic")
    ap.add_argument("--platform", choices=P.PLATFORMS)
    ap.add_argument("--tone")
    ap.add_argument("--output-type", choices=P.OUTPUT_TYPES)
    ap.add_argument("--facts", default="", help="optional facts or metrics the agent may use")
    ap.add_argument("--model", default=None, help=f"Ollama model (default {tools.DEFAULT_MODEL})")
    ap.add_argument("--history", action="store_true", help="show the last saved topics and exit")
    args = ap.parse_args()

    if args.history:
        show_history()
        return

    model = args.model or tools.DEFAULT_MODEL
    ok, message = tools.check_ollama(model)
    print(f"\n=== TrendPilot: local agentic AI for viral content ideas ===\nModel: {model}\n{message}")
    if not ok:
        sys.exit(1)

    memory = MemoryStore(Path(__file__).resolve().parent / "outputs" / "saved_results" / "memory.json")
    prefs = memory.preferences()

    if args.topic:
        topic = args.topic
        platform = args.platform or prefs.get("platform") or "LinkedIn"
        tone = args.tone or prefs.get("tone") or P.TONES[0]
        output_type = args.output_type or prefs.get("output_type") or "Post + Reel script"
        facts = args.facts
    else:
        topic = input("\nEnter your topic: ").strip()
        platform = choose("Choose platform:", P.PLATFORMS, prefs.get("platform"))
        tone = choose("Choose tone:", P.TONES, prefs.get("tone"))
        output_type = choose("Choose output type:", P.OUTPUT_TYPES, prefs.get("output_type"))
        facts = input("\nAny real facts or metrics the agent may use? (optional, press Enter to skip): ").strip()

    agent = TrendPilotAgent(llm=tools.make_llm(model), memory=memory)
    print("\nWorking... (a small local model can take a few minutes)\n")
    try:
        result = agent.run(topic, platform, tone, output_type, facts)
    except tools.OllamaError as exc:
        print(f"\nOllama problem: {exc}")
        sys.exit(1)
    except ValueError as exc:
        print(f"\n{exc}")
        sys.exit(1)

    print("\n" + "=" * 60 + "\nFINAL OUTPUT\n" + "=" * 60 + "\n")
    print(format_console(result))
    print(f"Finished in {result['elapsed_seconds']} seconds using {len(result['tool_calls'])} tool calls.")


if __name__ == "__main__":
    main()
