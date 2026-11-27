# Test cases and results

Model: `gemma3:4b`. Run with `python tests/run_tests.py`. **Fill in the 'Useful?' column yourself** after reading each saved output.

| # | Topic | Platform | Tone | Expected output | Tools used | Saved file | Auto notes | Useful? |
|---|---|---|---|---|---|---|---|---|
| 1 | YOLOv8 helmet detection | LinkedIn | Professional | Post + hashtags | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/yolov8_helmet_detection_linkedin_post_20261126_050042.md` | none | (Yes / No) |
| 2 | AI internship experience | LinkedIn | Motivational | Post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, Caption Writer (revision), File Saver, Memory Tool (store) | `outputs/generated_posts/ai_internship_experience_linkedin_post_20261126_051748.md` | revised once: caption | (Yes / No) |
| 3 | Python learning journey | Instagram Reels | Funny | Reel script | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Reel Script Generator, Title and Thumbnail Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_scripts/python_learning_journey_instagram_reels_script_20261125_011013.md` | none | (Yes / No) |
| 4 | Machine learning project | X / Twitter | Short and catchy | Short post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/machine_learning_project_x_twitter_post_20261126_050318.md` | none | (Yes / No) |
| 5 | Data annotation struggles | LinkedIn | Humorous | Post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/data_annotation_struggles_linkedin_post_20261125_063929.md` | none | (Yes / No) |
| 6 | Model failed in production | Instagram Reels | Meme style | Reel script | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Reel Script Generator, Title and Thumbnail Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_scripts/model_failed_in_production_instagram_reels_script_20261125_065224.md` | none | (Yes / No) |
| 7 | Final year project | LinkedIn | Professional | Portfolio post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, Caption Writer (revision), File Saver, Memory Tool (store) | `outputs/generated_posts/final_year_project_linkedin_post_20261126_052232.md` | revised once: caption | (Yes / No) |
| 8 | Computer vision project | YouTube Shorts | Exciting | Video script | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Reel Script Generator, Title and Thumbnail Generator, Content Reviewer, Reel Script Generator (revision), File Saver, Memory Tool (store) | `outputs/generated_scripts/computer_vision_project_youtube_shorts_script_20261126_052744.md` | revised once: script | (Yes / No) |
| 9 | Debugging FastAPI | X / Twitter | Funny | Short post | (failed) | - | Ollama took too long to answer. Try a smaller model or a shorter request. | No |
| 10 | Open-source contribution | LinkedIn | Inspirational | Post | Memory Tool (recall), Goal Analyzer, Trend Idea Generator, Angle Selector, Caption Writer, Hashtag Generator, Content Reviewer, File Saver, Memory Tool (store) | `outputs/generated_posts/open_source_contribution_linkedin_post_20261126_050653.md` | none | (Yes / No) |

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

**Hook:** A tangled sensor network nearly stopped our environmental monitoring system.

**Caption:**

A tangled sensor network nearly stopped our environmental monitoring system.

We developed a system for automated environmental monitoring.

The core challenge was integrating a novel sensor network – comprised of temperature, humidity, and pressure sensors – with existing data processing pipelines.

Initially, the data stream from the new sensors was inconsistent, leading to significant discrepancies in our analysis.

It required a fundamental shift in our approach to data streaming and real-time analysis.

We spent considerable time debugging and refining the system’s architecture, focusing on optimizing data transmission protocols and implementing robust error handling.

If you’ve ever encountered a technical roadblock that threatened to derail a project, you understand the feeling of frustration and the need for a calm, methodical approach.

This experience was a crucial lesson in adaptability and collaborative problem-solving, highlighting the importance of clear communication between team members.

The project’s completion underscores the importance of rigorous testing and iterative development.

What were the biggest technical challenges you faced during your final year projects?

**Hashtags:** #FinalYearProject #Engineering #DataStreaming #Innovation

**Review:** The hook is weak and doesn't immediately grab attention. While the content is clear, it’s a bit dry and could benefit from a more engaging narrative. Consider adding a brief detail about the sensor network or the specific data being monitored.

**Saved file:** `outputs/generated_posts/final_year_project_linkedin_post_20261126_052232.md`  
**Time:** 284.1 s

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

Failed: Ollama took too long to answer. Try a smaller model or a shorter request.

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
