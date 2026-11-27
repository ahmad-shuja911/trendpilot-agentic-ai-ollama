"""A fake language model for testing the agent logic without Ollama.

It answers according to the 'TASK: ...' marker at the top of each prompt.
Set `long_first_caption=True` to simulate a caption that is too long, which should
make the agent's reviewer ask for one revision.
"""


class FakeLLM:
    model = "fake-llm"

    def __init__(self, long_first_caption=False, bad_review_json=False, placeholder_caption=False,
                 stubborn_placeholder=False, bad_title_number=False, six_scenes=False, tone_flag=False, revision_error=False,
                 always_long=False):
        self.long_first_caption = long_first_caption
        self.bad_review_json = bad_review_json
        self.placeholder_caption = placeholder_caption          # first caption contains [Company Name]
        self.stubborn_placeholder = stubborn_placeholder        # every caption contains [Your Answer]
        self.bad_title_number = bad_title_number                # first title says "73.5% Accuracy"
        self.six_scenes = six_scenes                            # first script has 6 scenes
        self.always_long = always_long                          # every caption is far too long
        self.revision_error = revision_error                    # any revision call times out
        self.tone_flag = tone_flag                              # the reviewer says the tone is wrong
        self.caption_calls = 0
        self.prompts = []

    def __call__(self, prompt, temperature=0.7, max_tokens=600):
        self.prompts.append(prompt)
        if self.revision_error and "A reviewer found problems" in prompt:
            from app.tools import OllamaError
            raise OllamaError("Ollama took longer than 1 s to answer.")
        task = prompt.split("\n", 1)[0].replace("TASK:", "").strip()
        if task == "GOAL_ANALYSIS":
            return "AUDIENCE: Students and engineers learning computer vision\nGOAL: Show a real project honestly\nKEY POINTS:\n- Data quality matters\n- Labels were fixed\n- Model was evaluated"
        if task == "TREND_IDEAS":
            return ("1. The label bug - How a labelling mistake hid most of my training data\n"
                    "2. Before and after - Results before and after cleaning the dataset\n"
                    "3. Myth busting - A bigger model is not always the answer\n"
                    "4. Behind the scenes - A day of annotating images\n"
                    "5. Lessons learned - Five lessons from my first detector")
        if task == "SELECT_ANGLE":
            return "1"
        if task == "CAPTION":
            self.caption_calls += 1
            if (self.long_first_caption and self.caption_calls == 1) or self.always_long:
                body = "This is a very long caption. " * 120
                return f"HOOK: I trained a helmet detector and the model was not the problem\nCAPTION:\nI trained a helmet detector and the model was not the problem\n\n{body}"
            extra = ""
            if self.stubborn_placeholder:
                extra = " Tell me [Your Answer]."
            elif self.placeholder_caption and self.caption_calls == 1:
                extra = " I work at [Company Name]."
            return ("HOOK: I trained a helmet detector and the model was not the problem\nCAPTION:\n"
                    "I trained a helmet detector and the model was not the problem\n\n"
                    f"The real issue was my labels. After fixing them I retrained the model.{extra}\n\n"
                    "What was your biggest data lesson?\n#ComputerVision #YOLOv8")
        if task == "HASHTAGS":
            return "#ComputerVision #YOLOv8 #AI #DeepLearning #Python"
        if task == "REEL_SCRIPT":
            if self.six_scenes and "A reviewer found problems" not in prompt:
                return "HOOK: Six scenes is too many\n" + "\n".join(
                    f"SCENE {i} ({i * 5 - 5}-{i * 5}s)\nVisual: Shot {i}\nVoiceover: Line {i}." for i in range(1, 7))
            return ("HOOK: Can AI spot a missing helmet?\nSCENE 1 (0-5s)\nVisual: Raw photos\nVoiceover: Can AI spot a missing helmet?\n"
                    "SCENE 2 (5-15s)\nVisual: Labelling images\nVoiceover: First I labelled the data.\n"
                    "SCENE 3 (15-25s)\nVisual: Training curves\nVoiceover: Then I trained YOLOv8.\n"
                    "SCENE 4 (25-30s)\nVisual: Detections\nVoiceover: Follow for more projects.")
        if task == "TITLE_THUMBNAIL":
            if self.bad_title_number and "A reviewer found problems" not in prompt:
                return "TITLE: Helmet AI Hits 73.5% Accuracy\nTHUMBNAIL TEXT: 73.5% ACCURATE"
            return "TITLE: I Built an AI That Spots Missing Helmets\nTHUMBNAIL TEXT: HELMET AI"
        if task == "REVIEW":
            if self.bad_review_json:
                return "Looks good overall, nice hook, maybe add a metric."
            tone_ok = "false" if self.tone_flag else "true"
            return ('{"hook_strong": true, "clear": true, "tone_suitable": ' + tone_ok + ', "hashtags_relevant": true, '
                    '"platform_ready": true, "comments": "Clear and honest. Add one metric.", '
                    '"suggestions": ["Add one metric", "Add a call to action"]}')
        return "OK"
