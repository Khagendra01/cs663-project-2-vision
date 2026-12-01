# Speaker notes: CS663 Project 2 final presentation, Group 5

The slot is 10 minutes including questions. The script is 783 words, about 6 min 01 s read at 130 words a minute. The slide budgets add up to 6 min 20 s to allow for a slower pace and slide changes, which still leaves about 3 min 40 s for questions. Rehearse once with a timer.

Suggested split (change freely): Arnav on slides 1-3 and 6-7, Khagendra on slides 4-5 and 8, and each of you says your own line on slide 9. That is three handoffs.

## 1. Title  (0:00, about 10 s, 15 words)

Hi, we are Group 5, Arnav and Khagendra. Our project is the Dog Training Assistant.

## 2. Problem and users  (0:10, about 45 s, 87 words)

When you train a dog, the hard part is seeing the exact moment it breaks a sit, down or stay, so the reward often comes late. One photo cannot tell you whether the dog held the command; you have to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY and tap START. The phone then speaks and vibrates the result, so the trainer can keep their eyes on the dog.

## 3. Architecture  (0:55, about 55 s, 123 words)

On the phone, the camera feeds Model C, a detector that finds the dog, and then Model A, our posture classifier, on every frame. A state machine times the attempt and gives the verdict, all on the phone, so it works offline. Apart from an optional READY tie-break, we call the cloud only after the verdict: our fine-tuned Gemini, Model B, re-checks the two or three frames that decided it, and base Gemini writes a coaching tip. The cloud can annotate the verdict but never changes it, so the verdict never waits on the network. We also fine-tuned a second Gemini, v3, on whole video attempts we curated; it runs in offline evaluation and tied its base, so the live check keeps v2.

## 4. The models  (1:50, about 55 s, 105 words)

Model C, a pretrained detector, answers is there a dog and where; no frame is judged without it. Model A, MobileNetV3Small, which we fine-tuned ourselves, names the posture on every frame and is fast enough for the phone. Model B is gemini-3.5-flash, which we fine-tuned on Vertex AI. It is more accurate than Model A but takes seconds per call, so it checks the verdict instead of making it. A second fine-tune, v3, learned from whole video attempts instead of photos; it tied its base at 13 of 15 held-out attempts, so the app keeps v2. Base Gemini turns the result into one coaching tip.

## 5. Data and training  (2:45, about 50 s, 121 words)

We built two datasets. Dataset v4 is a thousand licensed Wikimedia photos, 250 per posture, split by uploader so one photographer's dogs stay in one split. Models A and B learn from the same split, so their test scores are comparable. The second dataset is video: 88 whole attempts we cut from 22 YouTube videos and labeled frame by frame, split by source video. Model A trained in two phases: first a new head on a frozen backbone, then the top 30 layers. Model B v2 is one epoch of supervised tuning on the training photos. Model B v3 trained on the video attempts; it tied its base at 13 of 15 held-out attempts, so the app keeps the single-image version.

## 6. Mobile application  (3:35, about 45 s, 76 words)

One screen shows the live preview with the dog's box and posture, the command pickers and START and STOP. Models C and A run on the phone, and a time-based state machine with 21 unit tests decides the verdict without the network. Then the result card shows Model B's check and a coaching tip, and every attempt is logged. These screenshots are from the Android emulator replaying a video, with the earlier version of Model B.

## 7. Evaluation and results  (4:20, about 55 s, 110 words)

We tested each model on held-out photos first, then the whole app. On the 235 test photos Model A got 74.9 percent, and Model B 89.4 percent against 88.1 for its base, a gain of three photos that comes mostly from fewer non-answers. For the whole system we replayed our project clips, which are not held out, through the app on the Android emulator with the earlier Model B, and four of five attempts gave the expected verdict; a re-run with the current model also gave SUCCESS. Models C and A take about 94 to 149 milliseconds per frame on the emulator. We have not measured a physical phone yet.

## 8. Failures and lessons learned  (5:15, about 45 s, 108 words)

Model A reads some standing dogs as sitting, 11 of 49 test photos, and in the emulator the Stand clip's dog was read as sitting, so the attempt never started. Model B gets only 38 of 62 walking photos right; most misses are read as standing. Our data is stock photos, not our own dogs. The lessons: judge the whole attempt, not one photo; keep the verdict on the phone and let the cloud only annotate it; and measure before choosing, since the whole frame beat the detector crop for Model A. Next we would build our own video dataset and test on a phone with real dogs.

## 9. Who did what  (6:00, about 20 s, 38 words)

Khagendra built the datasets, trained Model A, fine-tuned Gemini and set up the backend. Arnav built the on-device app that runs the three models, its state machine and the report. Thank you, we are happy to take questions.

End of talk: 6:20. Then questions.
