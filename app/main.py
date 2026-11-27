"""TrendPilot Streamlit demo.   Run from the project folder:   streamlit run app/main.py"""
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import streamlit as st                                  # noqa: E402

from app import prompts as P                            # noqa: E402
from app import tools                                   # noqa: E402
from app.agent import TrendPilotAgent                   # noqa: E402
from app.memory import MemoryStore                      # noqa: E402

st.set_page_config(page_title="TrendPilot", page_icon="🚀", layout="wide")
memory = MemoryStore(ROOT / "outputs" / "saved_results" / "memory.json")
prefs = memory.preferences()


def index_of(options, value, fallback=0):
    return options.index(value) if value in options else fallback


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.header("Settings")
    model = st.text_input("Ollama model", value=tools.DEFAULT_MODEL,
                          help="For example gemma3:4b, llama3.2:3b, phi3:mini or qwen2.5:3b")
    ok, message = tools.check_ollama(model)
    (st.success if ok else st.error)(message)

    st.header("Memory")
    recent = memory.recent(5)
    if recent:
        for e in reversed(recent):
            st.caption(f"{e['platform']} | {e['tone']}\n\n{e['topic']}")
        if st.button("Clear memory"):
            memory.clear()
            st.rerun()
    else:
        st.caption("Nothing saved yet.")

# ------------------------------------------------------------------ inputs
st.title("🚀 TrendPilot")
st.caption("A local agentic AI assistant (Ollama) that plans, uses tools, reviews and saves viral content ideas.")

col1, col2 = st.columns(2)
with col1:
    topic = st.text_area("Topic", placeholder="e.g. YOLOv8 helmet detection project", height=90)
    facts = st.text_area("Real facts or metrics the agent may use (optional)",
                         placeholder="e.g. 152 images, test mAP@0.5 of 0.735", height=70)
with col2:
    platform = st.selectbox("Platform", P.PLATFORMS, index=index_of(P.PLATFORMS, prefs.get("platform")))
    tone = st.selectbox("Tone", P.TONES, index=index_of(P.TONES, prefs.get("tone")))
    output_type = st.selectbox("Output type", P.OUTPUT_TYPES,
                               index=index_of(P.OUTPUT_TYPES, prefs.get("output_type"), 2))

generate = st.button("Generate", type="primary", disabled=not ok)

# ------------------------------------------------------------------ run the agent
if generate:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        log_lines = []
        log_box = st.empty()

        def live_log(msg):
            log_lines.append(msg)
            log_box.code("\n".join(log_lines), language="text")

        agent = TrendPilotAgent(llm=tools.make_llm(model), memory=memory, log_fn=live_log)
        try:
            with st.spinner("The agent is working. A small local model can take a few minutes..."):
                st.session_state["result"] = agent.run(topic, platform, tone, output_type, facts)
            st.session_state["log"] = log_lines
        except (tools.OllamaError, ValueError) as exc:
            st.error(str(exc))

# ------------------------------------------------------------------ show the result
result = st.session_state.get("result")
if result:
    st.divider()
    st.success(f"Done in {result['elapsed_seconds']} s. Saved to: {result['saved_file']}")
    if result.get("notice"):
        st.warning(result["notice"])

    left, right = st.columns([3, 2])
    with left:
        idea = result["content_idea"]
        st.subheader("Content idea")
        st.write(f"**{idea['title']}**: {idea['description']}")
        st.caption(f"Target audience: {result['audience']}")
        if result.get("hook"):
            st.subheader("Hook")
            st.info(result["hook"])
        if result.get("caption"):
            st.subheader(f"{result['platform']} caption")
            st.text(result["caption"])
        if result.get("hashtags"):
            st.subheader("Hashtags")
            st.write(" ".join(result["hashtags"]))
        if result.get("reel_script"):
            st.subheader("Reel / video script")
            st.text(result["reel_script"])
        if result.get("title"):
            st.subheader("Title and thumbnail text")
            st.write(f"**Title:** {result['title']}")
            st.write(f"**Thumbnail text:** {result.get('thumbnail_text', '')}")
    with right:
        rv = result["review"]
        st.subheader("Review")
        st.write(rv.get("comments") or "No comments.")
        for s in rv.get("suggestions", []):
            st.markdown(f"- {s}")
        if result.get("revised"):
            st.caption("Revised once after review: " + ", ".join(result.get("revised_parts", [])))
        for fix in result.get("auto_fixes", []):
            st.caption(f"Automatic fix: {fix}")
        st.subheader("Validation checks")
        for c in rv.get("checks", []):
            st.markdown(f"{'✅' if c['passed'] else '❌'} {c['name']} ({c['note']})")
        st.subheader("Agent plan")
        for i, step in enumerate(result["plan"], 1):
            st.markdown(f"{i}. {step}")
        with st.expander("Tool calls"):
            for t in result["tool_calls"]:
                st.write(f"{'✅' if t['ok'] else '❌'} {t['tool']} ({t['seconds']} s)")

    st.subheader("Save result")
    default_md = tools.render_full_markdown(result)
    edited = st.text_area("Edit the final text if you like, then save a copy", value=default_md, height=260)
    if st.button("Save result"):
        out = ROOT / "outputs" / "saved_results" / f"{tools.slugify(result['topic'])}_edited_{datetime.now():%Y%m%d_%H%M%S}.md"
        out.write_text(edited, encoding="utf-8")
        st.success(f"Saved: {out.relative_to(ROOT).as_posix()}")
