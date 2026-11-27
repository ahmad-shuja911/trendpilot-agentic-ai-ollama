"""Logic tests that run without Ollama:  python tests/test_agent_mock.py   (or: python -m pytest tests)"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.agent import TrendPilotAgent          # noqa: E402
from app.memory import MemoryStore             # noqa: E402
from app import tools                          # noqa: E402
from fake_llm import FakeLLM                   # noqa: E402


def make_agent(tmp, llm=None):
    root = Path(tmp)
    return TrendPilotAgent(llm=llm or FakeLLM(), memory=MemoryStore(root / "memory.json"),
                           log_fn=lambda m: None, root=root), root


def test_full_run_saves_files_and_uses_tools():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp)
        r = agent.run("YOLOv8 helmet detection", "LinkedIn", "Professional but exciting", "Full content plan")
        used = {t["tool"] for t in r["tool_calls"]}
        assert len(used) >= 3 and "File Saver" in used
        assert (root / r["saved_file"]).exists()
        assert (root / r["saved_files"]["result_json"]).exists()
        assert r["hook"] and r["caption"] and r["hashtags"] and r["reel_script"] and r["title"]
        assert 3 <= len(r["hashtags"]) <= 5
        assert not any(ln.strip().startswith("#") for ln in r["caption"].splitlines())


def test_memory_is_written_and_recalled():
    with tempfile.TemporaryDirectory() as tmp:
        llm = FakeLLM()
        agent, root = make_agent(tmp, llm)
        agent.run("First topic", "LinkedIn", "Motivational", "Post")
        assert len(agent.memory.all()) == 1
        agent.run("Second topic", "LinkedIn", "Motivational", "Post")
        assert len(agent.memory.all()) == 2
        # the second run's prompts should contain the memory of the first topic
        assert any("First topic" in p for p in llm.prompts)
        assert agent.memory.preferences()["tone"] == "Motivational"


def test_reviewer_triggers_one_revision_for_a_too_long_caption():
    with tempfile.TemporaryDirectory() as tmp:
        llm = FakeLLM(long_first_caption=True)
        agent, root = make_agent(tmp, llm)
        r = agent.run("Helmet project", "X / Twitter", "Short and catchy", "Post")
        assert r["revised"] is True
        assert llm.caption_calls == 2
        assert len(r["caption"]) <= 280 < len(r["caption_before_revision"])


def test_reel_only_and_unparseable_review():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(bad_review_json=True))
        r = agent.run("Debugging FastAPI", "TikTok", "Funny / humorous", "Reel script")
        assert "caption" not in r and r["reel_script"]
        assert r["review"]["llm_review_parsed"] is False
        assert (root / r["saved_files"]["script"]).exists()


def test_helpers():
    assert tools._json_from_text("noise {'a': true,} end") == {"a": True}
    assert tools.slugify("YOLOv8 Helmet Detection Project!") == "yolov8_helmet_detection_project"
    assert tools.hashtag_generator(lambda *a, **k: "ai python", "a topic", "TikTok", "x")[0].startswith("#")


def test_placeholder_triggers_revision_that_removes_it():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(placeholder_caption=True))
        r = agent.run("Open-source contribution", "LinkedIn", "Inspirational", "Post")
        assert "caption" in r["revised_parts"]
        assert "[" not in r["caption"] and not r.get("auto_fixes")


def test_placeholder_that_survives_revision_is_removed_automatically():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(stubborn_placeholder=True))
        r = agent.run("Open-source contribution", "LinkedIn", "Inspirational", "Post")
        assert "[" not in r["caption"]
        assert r["auto_fixes"], "expected an automatic fix to be recorded"
        assert "[" not in (root / r["saved_files"]["post"]).read_text()


def test_invented_metric_in_title_is_caught_and_fixed():
    facts = "mAP@0.5 of 0.735 on a test set of 16 images"
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(bad_title_number=True))
        r = agent.run("YOLOv8 helmet detection", "YouTube Shorts", "Exciting", "Full content plan", facts)
        assert "title" in r["revised_parts"]
        assert "73.5" not in r["title"] and "73.5" not in r["thumbnail_text"]


def test_number_and_placeholder_helpers():
    assert tools.find_unsupported_numbers("Hit 73.5% accuracy", "mAP@0.5 of 0.735") == ["73.5%"]
    assert tools.find_unsupported_numbers("mAP@0.5 of 0.735 on 16 images", "mAP@0.5 of 0.735, 16 images") == []
    assert tools.find_unsupported_numbers("5 tips for 30 seconds", "") == []
    assert tools.find_placeholders("Join [Company Name] at <link> now") == ["[Company Name]", "<link>"]
    assert tools.remove_placeholders("Good line.\nTell me [Your Answer]. Keep this.\nAt [Company].") == \
        "Good line.\nKeep this."


def test_six_scene_script_is_revised_to_four_or_five():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(six_scenes=True))
        r = agent.run("Computer vision project", "YouTube Shorts", "Exciting", "Reel script")
        assert "script" in r["revised_parts"]
        scenes = len(__import__("re").findall(r"(?im)^\s*scene\s*\d+", r["reel_script"]))
        assert 4 <= scenes <= 5


def test_wrong_tone_from_reviewer_triggers_caption_revision():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(tone_flag=True))
        r = agent.run("Debugging FastAPI", "X / Twitter", "Funny", "Post")
        assert "caption" in r["revised_parts"]
        assert any("tone" in t for t in agent.llm.prompts if "A reviewer found problems" in t)


def test_notice_only_when_no_facts_are_given():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp)
        a = agent.run("Final year project", "LinkedIn", "Professional", "Post")
        b = agent.run("Final year project", "LinkedIn", "Professional", "Post", "A dataset of 152 images")
        assert a.get("notice") and "notice" not in b
        assert "Note:" in (root / a["saved_files"]["post"]).read_text()


def test_tidy_removes_extra_blank_lines():
    assert tools._tidy("one  \n\n\n\ntwo \n") == "one\n\ntwo"


def test_revision_timeout_keeps_first_draft_instead_of_failing():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(placeholder_caption=True, revision_error=True))
        r = agent.run("Open-source contribution", "LinkedIn", "Inspirational", "Post")
        assert r["saved_file"] and (root / r["saved_file"]).exists()
        assert any("skipped" in f for f in r["auto_fixes"])
        assert "[" not in r["caption"]            # the placeholder is still removed automatically


def test_no_facts_rule_is_in_the_prompt_only_without_facts():
    with tempfile.TemporaryDirectory() as tmp:
        llm = FakeLLM()
        agent, root = make_agent(tmp, llm)
        agent.run("Final year project", "LinkedIn", "Professional", "Post")
        assert any("gave no details about their own work" in p for p in llm.prompts)
        llm.prompts.clear()
        agent.run("Final year project", "LinkedIn", "Professional", "Post", "A weather station built with an ESP32")
        assert not any("gave no details about their own work" in p for p in llm.prompts)


def test_caption_that_stays_too_long_is_shortened_automatically():
    with tempfile.TemporaryDirectory() as tmp:
        agent, root = make_agent(tmp, FakeLLM(always_long=True))
        r = agent.run("Final year project", "LinkedIn", "Professional", "Post")
        assert len(r["caption"]) <= 1300
        assert any("shortened" in f for f in r["auto_fixes"])
        assert not [c for c in r["review"]["checks"] if c["blocking"] and not c["passed"]]


def test_trim_keeps_hook_and_closing_question():
    paras = ["Hook line here."] + [f"Middle paragraph number {i} " + "word " * 40 for i in range(8)] + ["Your turn, what do you think?"]
    out = tools.trim_to_limit("\n\n".join(paras), 600)
    assert len(out) <= 600 and out.startswith("Hook line here.") and out.endswith("what do you think?")


def test_x_hook_is_the_first_sentence_of_the_post():
    angle = {"title": "t", "description": "d"}
    llm = lambda *a, **k: "HOOK: Something totally different\nCAPTION:\nYour app is weird. It might be tired."
    out = tools.caption_writer(llm, "FastAPI", "X / Twitter", "Funny", angle, "devs", [])
    assert out["hook"] == "Your app is weird."


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"\nAll {len(tests)} tests passed.")
