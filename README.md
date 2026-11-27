# TrendPilot: A Local Agentic AI Assistant Using Ollama

AIRI Team PITB, AI Internship Task 2 (Option A)
Author: **Ahmad Shuja**

TrendPilot takes a topic, a platform and a tone, and produces a complete content plan: content idea, target audience, hook, caption, hashtags, short video script, title, thumbnail text and review comments. Everything runs on a **local language model through Ollama** (`gemma3:4b`), so no text leaves the computer.

It is an **agent**, not a chatbot. It plans the work, chooses and calls tools, remembers earlier runs, reviews its own output against rules, rewrites the faulty part, and saves the result to files.

![Streamlit demo showing the tool calls](screenshots/demo_output.png)

## Agent workflow

![Agent workflow](screenshots/workflow_diagram.png)

Every tool call is printed or logged, for example `[Tool Called]: Caption Writer`, and every decision as `[Agent Decision]: ...`.

## Tools

| Tool | What it does |
|---|---|
| Goal Analyzer | Finds the audience, goal and key points for the topic |
| Trend Idea Generator | Creates 5 content angles for the platform |
| Angle Selector | The agent's decision step: picks the best angle |
| Caption Writer | Writes the hook and a platform-specific caption (also used for the revision) |
| Hashtag Generator | Suggests hashtags and keeps the count within the platform's range |
| Reel Script Generator | Writes a 30 to 45 second script with visuals and voiceover (4 to 5 scenes) |
| Title and Thumbnail Generator | Creates a catchy title and short thumbnail text |
| Content Reviewer | Model review plus rule-based validation checks |
| File Saver | Saves the post, script, full result (`.md`) and `.json` |
| Memory Tool | Recalls and stores previous topics, platforms, tones and hooks in JSON |

**Validation checks** (Content Reviewer): caption length per platform, hook length, hashtag count per platform, voiceover length for the video time, 4 to 5 scenes per script, no leftover `[placeholders]`, and no percentages, decimals or the word "accuracy" that are not in the facts the user gave. If a check fails, or the reviewer finds the hook weak, the content unclear or the tone wrong, the agent rewrites that part once with the exact feedback. A surviving placeholder is removed automatically and a caption that is still too long is shortened automatically. Every automatic fix is written into the review.

**Memory** (`outputs/saved_results/memory.json`): topic, platform, tone, angle, hook and saved file of each run. The agent adds a short summary of earlier work to its prompts so new content does not repeat old hooks, and the demos use your last settings as defaults.

**Facts:** the optional "facts" field lets you give real details and metrics. The prompts forbid inventing numbers or events. If no facts are given, every saved file carries a note that any example in the text was written by the model and must be replaced with real details before posting.

## Setup

1. **Install Ollama** (Linux):

   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama --version
   ```

2. **Pull a small model and test it:**

   ```bash
   ollama pull gemma3:4b
   ollama run gemma3:4b
   ```

   If your computer cannot run it, use `llama3.2:3b`, `phi3:mini` or `qwen2.5:3b`.

3. **Install the Python packages:**

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Run

**CLI demo:**

```bash
python demo.py
python demo.py --topic "YOLOv8 helmet detection project" --platform LinkedIn \
    --tone "Professional but exciting" --output-type "Post + Reel script" \
    --facts "Dataset of 152 images, 3 classes. Test set of 16 images. mAP@0.5 of 0.735 on the test set."
python demo.py --history
```

**Streamlit demo** (form, Generate and Save result buttons, tool-call list, memory sidebar):

```bash
streamlit run app/main.py
```

Use another model with `python demo.py --model llama3.2:3b` or `OLLAMA_MODEL=llama3.2:3b`. A very slow computer can raise the per-call limit with `OLLAMA_TIMEOUT` (seconds, default 1200).

## Tests

```bash
python tests/test_agent_mock.py     # 18 logic tests with a fake model (no Ollama needed)
python tests/run_tests.py           # the 10 required test cases with the real model
```

`run_tests.py` saves after every case and can be re-run: it only runs the cases that have not succeeded yet (`--all` runs all 10 again, `--only 7,9` runs some).

## Results

All 10 required test cases ran and saved their outputs (see `tests/test_cases.md` and `outputs/`). Each run uses 9 to 10 tool calls. The average run took about 400 seconds on my laptop (157 s for a short X post, 880 s for a reel script), and the same case can vary a lot with the laptop's load.

| # | Topic | Platform | Tone | Output | Useful? |
|---|---|---|---|---|---|
| 1 | YOLOv8 helmet detection | LinkedIn | Professional | Post | Yes |
| 2 | AI internship experience | LinkedIn | Motivational | Post | Partly |
| 3 | Python learning journey | Instagram Reels | Funny | Reel script | Yes |
| 4 | Machine learning project | X / Twitter | Short and catchy | Post | Partly |
| 5 | Data annotation struggles | LinkedIn | Humorous | Post | Yes |
| 6 | Model failed in production | Instagram Reels | Meme style | Reel script | Yes |
| 7 | Final year project | LinkedIn | Professional | Post | Partly |
| 8 | Computer vision project | YouTube Shorts | Exciting | Reel script | Partly |
| 9 | Debugging FastAPI | X / Twitter | Funny | Post | Partly |
| 10 | Open-source contribution | LinkedIn | Inspirational | Post | Partly |

"Useful?" is my own judgement: Yes = could be posted with small edits, Partly = needs real facts or edits.

Screenshots: `screenshots/ollama_running.png`, `screenshots/demo_output.png`, `screenshots/saved_file_output.png`.

## Error analysis (summary)

The full table with causes and results is in `report/final_report.pdf`.

| Test case | Problem | Fix | Result |
|---|---|---|---|
| Case 1 (first run) | Title said "73.5% Accuracy Achieved!" while the facts gave mAP@0.5 of 0.735 | Fact rules in prompts, check for numbers and "accuracy" not in the facts | Caption now uses 0.735 as given |
| Cases 4 and 10 | `[Project Area]`, `[Your Answer]` placeholders left after one revision | No-placeholder rule, exact feedback, automatic removal | Fixed |
| Case 9 | Not funny and self-contradicting | Tone guides with examples, stricter review, wrong tone triggers a rewrite | Improved, humour still mild |
| Case 9 | Run failed on a model timeout | Longer timeout, smaller token budget for short posts, failed revision keeps the first draft | Fixed |
| Cases 2, 7, 10 | Invented personal stories | Rules against inventing events, a no-facts rule, a note in saved files | Case 2 improved, case 7 still invents a detail |
| Case 8 | 6 scenes instead of 4 to 5 | Scene-count check that triggers a rewrite | Fixed |
| Case 7 | Caption of 1,318 characters (limit 1,300) | Revision with exact numbers, automatic shortening | Fixed |
| Final demo | Angle "Class Imbalance Insights" is not in the facts | Not fixed | Limitation |

## Limitations

- A small local model can ignore format and length rules or invent details. The agent parses defensively and checks key rules in code, but quality still depends on the model.
- Without real facts, stories and examples are made up by the model, so always replace them with your own details.
- The model reviewing itself is lenient, so a rule-based check is more reliable than the model's review.
- Content has not been tested for real engagement or virality.

## Ideas for improvement

Check every angle and claim against the facts, a second revision round for weak hooks, a user feedback loop ("make it funnier"), a web search tool, SQLite memory, PDF export, and a multi-agent version (planner, writer, reviewer). A GPU or a smaller model would make runs faster.

## Project structure

```
agentic_ai_task_2/
├── app/            main.py (Streamlit), agent.py, tools.py, memory.py, prompts.py
├── outputs/        generated_posts/, generated_scripts/, saved_results/
├── tests/          test_cases.md, run_tests.py, test_agent_mock.py, fake_llm.py
├── screenshots/    ollama_running.png, demo_output.png, saved_file_output.png
├── report/         final_report.pdf
├── demo.py         CLI demo
├── requirements.txt
└── README.md
```
