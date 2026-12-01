# Speaker notes: CS663 Project 2 final presentation, Group 5

The slot is 10 minutes including questions. The script is 988 words, about 7 min 36 s read at 130 words a minute. The slide budgets add up to 7 min 40 s to allow for a slower pace and slide changes, which still leaves about 2 min 20 s for questions. Rehearse once with a timer.

**Who speaks:** Khagendra opens and carries the main talk (slides 1, 3-5, 7 first half, 8, and the closing line). Arnav takes the problem setup (slide 2), the app (slide 6), the whole-system half of slide 7, and his own line on slide 9. Handoff cues are marked in brackets.

**Map (slide -> who -> point at):**

- 1 Title -> Khagendra -> face the class, point at the title once.
- 2 Problem and users -> Arnav -> point at the late-reward line, then the user lines. THEN PLAY THE VIDEO.
- 3 Architecture -> Khagendra -> phone lane first (C box, A posture, verdict), then cloud lane (v3 review), then the result card.
- 4 Models -> Khagendra -> point at each row as you name it: C, A, B v2, B v3, YOLO last.
- 5 Data -> Khagendra -> left side (images) first, then right side (attempts), then the split line.
- 6 Mobile application -> Arnav -> screenshot: preview and box, START button, result card (the screen from the video, up close).
- 7 Evaluation -> Khagendra then Arnav -> point at each row as you name it; Arnav points at the full-app and per-frame rows.
- 8 Failures and lessons -> Khagendra -> failures list first, lessons second, contribution line last.
- 9 Who did what -> both -> point at your own name when you speak.

**Video:** play the supplement video (real phone) right after slide 2, before the architecture. The audience sees one full attempt first, so every term after that (READY, verdict, review card) points at something they have already seen. In class, play the Stay attempt (about 1 min) to protect question time; the full supplement with both attempts is linked in the submission. Say one line first: "Here is the app running on a real phone." Arnav's full 4:34 demo is linked in the Canvas submission; play it in class only if Grewe asks.

## 1. Title  (0:00, about 10 s, 14 words)

*[point: Face the class. Point at the title once, then look at the audience.]*

**Khagendra:** We're Group 5, Arnav and Khagendra. Our project is called the Dog Training Assistant.

## 2. Problem and users  (0:10, about 45 s, 83 words)

*[point: Point at the line about the late reward when you say the reward comes late. Point at the user lines when you describe the owner propping up the phone. After your last line, play the video (see cue below).]*

*[hand to Arnav]*

**Arnav:** When training a dog, the hard part is catching exactly when it breaks a sit, down or stay. When we miss that moment, the reward comes late. To tell whether the dog held the command, we need to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY, then tap START. The phone speaks and vibrates the result, so they can keep their eyes on the dog.

**[PLAY VIDEO NOW]** Say: "Here is the app running on a real phone." Play the Stay attempt from the supplement video (about 1 min). Watch for: READY, START, the verdict, then the v3 review filling in on the card. When it ends, hand to Khagendra for slide 3.

## 3. Fast phone judgment + video-attempt review  (0:55, about 75 s, 196 words)

*[point: First half: point at the phone lane, top to bottom (C box, A posture, timing rules, verdict). Second half: point at the cloud lane (v3 review). At "both appear on the result card", point at the result card box.]*

*[hand to Khagendra]*

**Khagendra:** You just saw one attempt. Here's what happens inside during an attempt. Model C finds the dog and draws a box around it. Model A reads posture. It always picks one of four postures, even in an empty room. Model C makes sure that reading only counts when a dog is there. Model A reads the whole picture because cropping to the box did worse in our tests. The READY gate checks the dog's starting pose before enabling START. Timing rules track posture over time and produce a verdict: SUCCESS, EARLY_BREAK, or UNCERTAIN. The phone speaks that verdict right away. Our first version sent every frame to the cloud and took about 3.5 seconds per frame, far too slow to catch a break. That is why the verdict lives on the phone. Then we send frames to the cloud. Model B uses Gemini. Its video-trained version, B v3, reviews the whole attempt and gives its own verdict and a coaching note. Both appear on the result card. The cloud verdict can differ from the phone's verdict, which stays on the card. The older, photo-trained B v2 checks single frames and can also help the READY gate.

## 4. Different models, different jobs  (2:10, about 60 s, 121 words)

*[point: Point at each row as you name it: Model C row, Model A row, B v2 row, B v3 row, YOLO row last. At "the exact scores are on the slide", sweep your hand across the right column.]*

**Khagendra:** These five rows show the models behind those three jobs: finding the dog, reading posture, and reviewing the attempt. For Model C, we used a pretrained model with its existing training. EfficientDet runs in the app, and we used YOLO for an offline comparison. Model A reads posture on the phone. We trained it on 626 images. For the cloud review, we fine-tuned B v2 and B v3, meaning we trained them further on our own data. B v2 checks single images, and B v3 reviews whole attempts. B v3 matched the accuracy of its base model—the original model before our training—on fifteen held-out attempts. These were test attempts it never saw during training. The exact scores are on the slide.

## 5. Images and whole video attempts  (3:10, about 55 s, 101 words)

*[point: Point at the left column (1,000 images) first. Then the right column (88 attempts). When you say the split is by source video, point at the split line under the attempts.]*

**Khagendra:** That training used two datasets. First, we used a dataset of one thousand labeled images for Model A and B v2. Then we collected eighty-eight dog-training attempts from public videos and labeled them by hand. For each attempt, we marked the posture in every sampled frame, the final verdict, and when the dog reached the target. Sixty-two attempts went into training B v3. We split the data by source video, so test attempts came from videos the model never saw during training. The dataset was uneven. Most attempts were Down. Only ten were Sit. The test set had no UNCERTAIN examples.

## 6. Mobile application  (4:05, about 55 s, 120 words)

*[point: Point at the screenshot: the live preview and dog box first, then the START button, then the result card. This is the same screen from the video, now up close.]*

*[hand to Arnav]*

**Arnav:** We brought these models together in an app where the attempt happens on one screen. The live preview shows the dog's box and posture, alongside command pickers and START and STOP buttons. Models C and A run on the phone. Timing rules decide the verdict without internet. We checked those rules with 21 unit tests. The result card then shows the B v3 review, Model B's frame check, and a coaching tip. Every attempt is saved as a log file. These screenshots show an emulator, a simulated phone running on a computer. It replayed a video with the earlier Model B. The supplement video is a second short video we recorded on a real phone. It shows the current app.

## 7. Evaluation and results  (5:00, about 70 s, 139 words)

*[point: Khagendra: point at the Model A row, then the B v2 row, then the v3 rows. Arnav: point at the full-app row, then the per-frame row.]*

*[hand to Khagendra]*

**Khagendra:** We tested both the individual models and the app. Model A scored 74.9 percent on 235 held-out test images. B v2 scored 89.4 percent on photos, compared with 88.1 for its base model. That's three more photos correct, mainly because it gave fewer non-answers after training. For whole-attempt review, B v3 tied its base model at 13 of 15. We also checked its live review connection against the deployed server using held-out attempts.

**Arnav:** For the app test, we replayed our project clips on the emulator with the earlier Model B. Four of five attempts gave the expected verdict. A re-run with the current model also gave SUCCESS. The phone models took about 94 to 149 milliseconds per frame on the emulator. The supplement video shows the current build on a real phone. The remaining numbers are on the slide.

## 8. Failures and lessons learned  (6:10, about 70 s, 173 words)

*[point: Point at the failures list during the first half. Move to the lessons for the second half. Point at the takeaway line when you say what we built.]*

*[hand to Khagendra]*

**Khagendra:** Those tests also showed where attempts can go wrong. Model A mistook standing for sitting in 11 of 49 standing test images. In one emulator clip, it read the dog as sitting, so the attempt never started. B v2 got 38 of 62 walking photos right. Most misses were read as standing. A single photo cannot show movement. Our data comes from stock photos and public videos. Testing with our own dogs is still ahead. Our phone testing is limited to one supplement recording, with larger measurements still to come. We learned to judge the whole attempt over time, keep the verdict on the phone, and add the cloud review alongside it. We also learned to measure before choosing: the whole frame beat the detector crop for Model A. What we built is a complete system: the phone judges live, the cloud reviews after, and every attempt is logged. The attempt dataset and these measurements are what we take forward. Next, we would collect our own video dataset and test with real dogs.

## 9. Who did what  (7:20, about 20 s, 41 words)

*[point: Point at your own name and line when you speak. Khagendra closes facing the class.]*

**Khagendra:** I'm Khagendra. I built the datasets, trained Model A, fine-tuned Gemini and set up the backend.

**Arnav:** I'm Arnav. I built the on-device app that runs the three models, its state machine and the report.

**Khagendra:** Thank you. We're happy to take questions.

End of talk: 7:40. Then questions.
