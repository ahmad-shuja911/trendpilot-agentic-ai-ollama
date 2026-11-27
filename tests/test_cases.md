# Test cases and results

Model: `gemma3:4b`. Run with `python tests/run_tests.py`. Useful? = Yes (could be posted with small edits), Partly (needs real facts or edits), No (not usable). Ratings are the author's judgement after reading each output.

| # | Topic | Platform | Tone | Expected output | Tools used | Saved file | Auto notes | Useful? |
|---|---|---|---|---|---|---|---|---|
| 1 | YOLOv8 helmet detection | LinkedIn | Professional | Post + hashtags | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/yolov8_helmet_detection_linkedin_post_20261126_050042.md` | none | Yes |
| 2 | AI internship experience | LinkedIn | Motivational | Post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, Caption Writer (revision), File Saver, Memory Tool (store) | `outputs/generated_posts/ai_internship_experience_linkedin_post_20261126_051748.md` | revised once: caption | Partly |
| 3 | Python learning journey | Instagram Reels | Funny | Reel script | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Reel Script Generator, Title and Thumbnail Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_scripts/python_learning_journey_instagram_reels_script_20261125_011013.md` | none | Yes |
| 4 | Machine learning project | X / Twitter | Short and catchy | Short post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/machine_learning_project_x_twitter_post_20261126_050318.md` | none | Partly |
| 5 | Data annotation struggles | LinkedIn | Humorous | Post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/data_annotation_struggles_linkedin_post_20261125_063929.md` | none | Yes |
| 6 | Model failed in production | Instagram Reels | Meme style | Reel script | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Reel Script Generator, Title and Thumbnail Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_scripts/model_failed_in_production_instagram_reels_script_20261125_065224.md` | none | Yes |
| 7 | Final year project | LinkedIn | Professional | Portfolio post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, Caption Writer (revision), File Saver, Memory Tool (store) | `outputs/generated_posts/final_year_project_linkedin_post_20261126_141814.md` | revised once: caption | Partly |
| 8 | Computer vision project | YouTube Shorts | Exciting | Video script | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Reel Script Generator, Title and Thumbnail Generator, Content Reviewer, Reel Script Generator (revision), File Saver, Memory Tool (store) | `outputs/generated_scripts/computer_vision_project_youtube_shorts_script_20261126_052744.md` | revised once: script | Partly |
| 9 | Debugging FastAPI | X / Twitter | Funny | Short post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, Caption Writer (revision), File Saver, Memory Tool (store) | `outputs/generated_posts/debugging_fastapi_x_twitter_post_20261126_142210.md` | revised once: caption | Partly |
| 10 | Open-source contribution | LinkedIn | Inspirational | Post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/open_source_contribution_linkedin_post_20261126_050653.md` | none | Partly |

## Full outputs

### Test 1: YOLOv8 helmet detection (LinkedIn, Professional)

**Input prompt:** topic = YOLOv8 helmet detection; platform = LinkedIn; tone = Professional; output type = Post; facts = Dataset of 152 images, 3 classes (helmet, no-helmet, person). Test set of 16 images. mAP@0.5 of 0.735 on the test set.

**Hook:** A 0.735 mAP for helmet detection with YOLOv8 is within reach.

**Caption:**

A 0.735 mAP for helmet detection with YOLOv8 is within reach.

We’ve developed a YOLOv8 model specifically for helmet detection.

The model was trained on a dataset of 152 images. 

This dataset includes three classes: helmet, no-helmet, and person.

On the 16-image test set, the model achieved a mean Average Precision (mAP) of 0.735 at IoU=0.5.

This represents a significant step forward in automated safety monitoring.

We believe this work has potential applications in various domains.

Do you see similar challenges in your research or engineering work?

**Hashtags:** #YOLOv8 #HelmetDetection #ComputerVision #SafetyMonitoring

**Review:** The post is concise and clearly states the key finding. However, adding a brief explanation of what mAP means would improve accessibility for a wider audience. The question at the end is a good engagement tactic.

**Saved file:** `outputs/generated_posts/yolov8_helmet_detection_linkedin_post_20261126_050042.md`  
**Time:** 244.1 s

### Test 2: AI internship experience (LinkedIn, Motivational)

**Input prompt:** topic = AI internship experience; platform = LinkedIn; tone = Motivational; output type = Post

**Hook:** Forget everything you thought you knew about AI speed.

**Caption:**

Forget everything you thought you knew about AI speed.

The AI world often presents a picture of instant mastery.

It’s a powerful illusion.

This internship has pushed me to connect what I’ve learned in theory with the messy reality of building AI systems.

I’m learning to collaborate with a team – a group tackling incredibly complex problems in a fast-paced environment.

The challenges we’re facing aren’t easy, but they're teaching me the importance of persistence.

If you’ve ever felt frustrated when a project doesn’t go as planned, remember this: setbacks are valuable lessons in disguise.

What’s one thing you’ve learned recently that shifted your perspective?

**Hashtags:** #AI #ArtificialIntelligence #Internship #MachineLearning #CareerDevelopment

**Review:** The hook is a bit simplistic and doesn't immediately grab attention. While the content is clear, it leans towards a generic motivational tone. Consider adding a specific detail or a slightly more engaging question to the caption.

**Saved file:** `outputs/generated_posts/ai_internship_experience_linkedin_post_20261126_051748.md`  
**Time:** 290.1 s

### Test 3: Python learning journey (Instagram Reels, Funny)

**Input prompt:** topic = Python learning journey; platform = Instagram Reels; tone = Funny; output type = Reel script

**Hook:** I just learned Python… and I think my computer is plotting against me.

**Script:**

```text
HOOK: “I just learned Python… and I think my computer is plotting against me.”

SCENE 1 (0-5s)
Visual: Close-up of a confused face, typing rapidly on a laptop. Code “print('Hello, World!')” is visible on screen.
Voiceover: “Okay, so I wrote my first Python program. It’s just ‘Hello, World!’ Seriously?”

SCENE 2 (5-10s)
Visual: Zoom out to show the laptop screen displaying the output: “Hello, World!” in large, bold letters. The face from Scene 1 is now wide-eyed and panicked.
Voiceover: “But… it *worked*? It actually *worked*? This is terrifying!”

SCENE 3 (10-15s)
Visual: Hand dramatically swiping at the screen as if trying to stop the output.
Voiceover: “I thought the computer would crash! I was expecting a virus! I prepared for a digital apocalypse!”

SCENE 4 (15-20s)
Visual: Close-up of the laptop screen again, showing “Hello, World!” still running. The face from Scene 1 is now slightly bewildered.
Voiceover: “It’s just… text? This is way more dramatic than I anticipated.”

SCENE 5 (20-30s)
Visual: Smiling face, typing on a laptop. Code “print('Hello, World!')” is visible.
Voiceover: “Don’t let the first step scare you. Python’s fun. Start your journey today!”
```

**Title:** My First Python Program Made Me Question Everything

**Review:** The Reel effectively captures the humorous feeling of a beginner's surprise. The escalating panic is well-executed. A slightly faster pace in the final scene would heighten the comedic effect.

**Saved file:** `outputs/generated_scripts/python_learning_journey_instagram_reels_script_20261125_011013.md`  
**Time:** 880.1 s

### Test 4: Machine learning project (X / Twitter, Short and catchy)

**Input prompt:** topic = Machine learning project; platform = X / Twitter; tone = Short and catchy; output type = Post

**Hook:** Our model suddenly got… confused.

**Caption:**

Our model suddenly got… confused. It’s learning something, but we caught a performance drop before it mattered. Vigilance is key. Watch your models closely.

**Hashtags:** #MachineLearning #AI

**Review:** The hook is intriguing and immediately grabs attention. However, adding a bit more context about *what* the model was doing would strengthen the post further. It’s a solid start!

**Saved file:** `outputs/generated_posts/machine_learning_project_x_twitter_post_20261126_050318.md`  
**Time:** 156.6 s

### Test 5: Data annotation struggles (LinkedIn, Humorous)

**Input prompt:** topic = Data annotation struggles; platform = LinkedIn; tone = Humorous; output type = Post

**Hook:** My team and I just experienced the Labeling Lottery.

**Caption:**

My team and I just experienced the Labeling Lottery.

It's a surprisingly common phenomenon. Labeling data is *hard*. Seriously, it’s like trying to herd cats with a laser pointer.

We were tasked with annotating images for an object detection project. 

We spent hours meticulously drawing boxes around what we *thought* were the correct objects.

Only to realize the data quality was… questionable. Let’s just say interpretations varied wildly.

One person saw a blurry blob as a “stylish scooter,” another insisted it was a “particularly aerodynamic pigeon.” 

The debate raged. 

Sometimes, you just want to throw your laptop out the window. (Don’t actually do that.)

It highlighted just how subjective the process can be, and the absolute need for clear, detailed guidelines.

It’s a constant reminder that human judgment is crucial, but also prone to error. 

What strategies do you use to mitigate these kinds of labeling discrepancies?

**Hashtags:** #DataAnnotation #MachineLearning #AIChallenges

**Review:** The anecdote is relatable and engaging, effectively illustrating the challenges of data labeling. However, the ‘throw your laptop out the window’ line feels slightly out of place for LinkedIn and could be toned down.

**Saved file:** `outputs/generated_posts/data_annotation_struggles_linkedin_post_20261125_063929.md`  
**Time:** 575.8 s

### Test 6: Model failed in production (Instagram Reels, Meme style)

**Input prompt:** topic = Model failed in production; platform = Instagram Reels; tone = Meme style; output type = Reel script

**Hook:** I just spent three hours debugging a model… and it did *this*.

**Script:**

```text
HOOK: “I just spent three hours debugging a model… and it did *this*.”

SCENE 1 (0-5s)
Visual: Close-up shot of a hand meticulously typing code into a laptop. Calm, focused expression.
Voiceover: “Okay, so I’m running my model. Step by step. Everything’s going perfectly.”

SCENE 2 (5-10s)
Visual: The laptop screen suddenly glitches, displaying a random image of a fluffy kitten.
Voiceover: “I’ve checked my variables, my logic… nothing seems wrong.”

SCENE 3 (10-15s)
Visual: The kitten image rapidly zooms and rotates on the screen, accompanied by a distorted sound effect.
Voiceover: “Then the model just… exploded. Literally.”

SCENE 4 (15-20s)
Visual: Quick cuts of the laptop displaying error messages, then a freeze frame of the kitten image dominating the screen.
Voiceover: “It’s like my code hates me. Or maybe the kitten just wanted attention.”

SCENE 5 (20-30s)
Visual: The presenter looks directly at the camera with a bewildered expression.
Voiceover: “Debugging is hard. Share your weird model crashes in the comments! Let’s see who else has a glitchy friend.”
```

**Title:** My Model Followed Instructions... Then Exploded

**Review:** The Reel effectively captures the frustration of debugging. The kitten imagery is a strong visual element, but the ending feels slightly abrupt. Consider adding a concluding thought or question.

**Saved file:** `outputs/generated_scripts/model_failed_in_production_instagram_reels_script_20261125_065224.md`  
**Time:** 775.2 s

### Test 7: Final year project (LinkedIn, Professional)

**Input prompt:** topic = Final year project; platform = LinkedIn; tone = Professional; output type = Post

**Hook:** The most frustrating part of a project isn't the initial design – it’s the hunt.

**Caption:**

The most frustrating part of a project isn't the initial design – it’s the hunt.

Debugging often feels like a bottomless pit.

Many students underestimate the sheer volume of time required to isolate and resolve unexpected behavior in complex systems.

We encountered significant difficulties integrating multiple hardware components. This is a recurring challenge when combining diverse systems.

Careful troubleshooting and redesign were necessary to overcome these technical hurdles. It highlighted the importance of anticipating potential integration issues.

The process demanded a collaborative approach and a flexible mindset. Shifting priorities and adapting to unforeseen technical limitations is essential.

Imagine a scenario where a core component isn’t behaving as expected.

Finding the root cause can take considerably longer than initially anticipated.

Successfully navigating these challenges requires patience and a willingness to adapt your strategy.

What strategies have you found most effective when facing unexpected behavior in your projects?

**Hashtags:** #FinalYearProject #EngineeringStudents #Debugging #TechChallenges

**Review:** The hook is a bit dramatic and doesn't immediately grab the reader. The content is clear but repetitive, and could benefit from a more specific example or a slightly more engaging call to action.

**Saved file:** `outputs/generated_posts/final_year_project_linkedin_post_20261126_141814.md`  
**Time:** 315.9 s

### Test 8: Computer vision project (YouTube Shorts, Exciting)

**Input prompt:** topic = Computer vision project; platform = YouTube Shorts; tone = Exciting; output type = Reel script

**Hook:** We built a computer vision model, and it completely lost it.

**Script:**

```text
HOOK: “We built a computer vision model, and it completely lost it.”

SCENE 1 (0-5s)
Visual: Close-up shot of a laptop screen displaying a photo of a red apple.
Voiceover: “We wanted to build a system that could recognize fruit.”

SCENE 2 (5-10s)
Visual: The same laptop screen now shows the model rapidly processing a series of images of apples.
Voiceover: “It was learning to analyze images, quickly and efficiently.”

SCENE 3 (10-20s)
Visual: The screen transitions through a fast montage of incorrect identifications: a bicycle is labeled as a bird, a potted plant is identified as a car, a brick wall is flagged as a beach.
Voiceover: “We noticed something unexpected. The model started getting confused.”

SCENE 4 (20-30s)
Visual: The laptop screen displays a complex image of a textured rug. The model confidently outputs “rug.” The camera zooms in on the screen.
Voiceover: “It was incredibly certain, even when the answer was obvious. This highlights how easily these systems can be tricked.”

SCENE 5 (30-45s)
Visual: The laptop screen displays the original apple photo again. The model now correctly identifies it.
Voiceover: “These systems are powerful, but they’re not perfect. If you’re interested in learning more about computer vision, check out our channel.”
```

**Title:** Computer Vision: When Confidence is a Lie

**Review:** The hook is weak and doesn’t immediately grab attention. The escalation of the model’s errors feels slow and lacks a clear comedic payoff. Consider a more immediate and surprising visual or voiceover to build intrigue.

**Saved file:** `outputs/generated_scripts/computer_vision_project_youtube_shorts_script_20261126_052744.md`  
**Time:** 311.3 s

### Test 9: Debugging FastAPI (X / Twitter, Funny)

**Input prompt:** topic = Debugging FastAPI; platform = X / Twitter; tone = Funny; output type = Post

**Hook:** Your app is glitching?

**Caption:**

Your app is glitching? Seriously, take a deep breath. It’s okay to stare at the code for a while. Like, a *long* while. Sometimes, the problem isn’t the code, it’s you. (Just kidding… mostly.)

**Hashtags:** #FastAPI #Debugging

**Review:** The hook is weak and doesn't immediately grab attention. The caption is a bit too self-deprecating and could be more helpful to users experiencing glitches. The 'it's you' line feels out of place.

**Saved file:** `outputs/generated_posts/debugging_fastapi_x_twitter_post_20261126_142210.md`  
**Time:** 235.6 s

### Test 10: Open-source contribution (LinkedIn, Inspirational)

**Input prompt:** topic = Open-source contribution; platform = LinkedIn; tone = Inspirational; output type = Post

**Hook:** Saying “no” saved my open-source project.

**Caption:**

Saying “no” saved my open-source project.

Sometimes, the most impactful decisions aren't about adding features.

Recently, a dedicated contributor proposed a complex new module for my computer vision project. It was ambitious, and frankly, a little overwhelming given our current scope.

I politely declined. 

It wasn't about dismissing their idea. It was about focusing our energy on what would truly deliver value to the community.

Working alongside experienced developers during that process revealed a clearer path forward – one that prioritized stability and core functionality.

This experience reinforced something vital: contributing to open-source isn’t just about building something. It’s about learning from a passionate community. 

It’s a chance to shape the future of technology alongside brilliant minds. 

What’s one time you’ve learned something valuable by saying “no”?

**Hashtags:** #opensource #community #development #softwareengineering

**Review:** The post is well-written and relatable. The narrative flow is logical and the concluding question encourages engagement. Consider adding a brief visual element (screenshot of the project or contributor) to increase impact.

**Saved file:** `outputs/generated_posts/open_source_contribution_linkedin_post_20261126_050653.md`  
**Time:** 214.6 s