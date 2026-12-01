# Speaker notes: CS663 Project 2 final presentation, Group 5

The slot is 10 minutes including questions. The script is 707 words, about 5 min 26 s read at 130 words a minute. The slide budgets add up to 6 min 15 s to allow for a slower pace and slide changes, which still leaves about 3 min 45 s for questions. Rehearse once with a timer.

**Who speaks:** Arnav opens (slides 1-3), Khagendra takes the models and data (slides 4-5), Arnav does the app (slide 6), slide 7 splits (Khagendra: model results, Arnav: whole-system results), Khagendra does failures and lessons (slide 8), and slide 9 is one line each. Handoff cues are marked in brackets.

## 1. Title  (0:00, about 10 s, 14 words)

**Arnav:** We're Group 5, Arnav and Khagendra. Our project is called the Dog Training Assistant.

## 2. Problem and users  (0:10, about 45 s, 85 words)

**Arnav:** When training a dog, the hard part is catching exactly when it breaks a sit, down or stay. We miss that moment, so the reward comes late. One photo can't show if the dog held the command. We need to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY, then tap START. The phone speaks and vibrates the result, so they can keep their eyes on the dog.

## 3. Fast phone judgment + video-attempt review  (0:55, about 55 s, 92 words)

**Arnav:** We use separate models for different jobs. C finds a candidate dog. Its presence gate decides if A's posture reading counts. A gets the whole frame because cropping reduced accuracy in our experiment. Timing rules give the phone's verdict. We also send ordered frames from the attempt to our video-trained Gemini v3. Its judgment and coaching appear separately on the result card. It can show a disagreement, but it can't overwrite the phone's result. The photo-trained v2 still checks decisive frames. It can also help the READY gate before an attempt starts.

## 4. Different models, different jobs  (1:50, about 50 s, 61 words)

*[hand to Khagendra]*

**Khagendra:** A is our fast posture model. B has two versions: v2 reads individual images, and v3 reads a sequence from one attempt. We hand-curated video attempts and fine-tuned v3 on them. It tied its base on fifteen held-out attempts, so we're not claiming an accuracy gain. C is pretrained. EfficientDet runs in the app. We used YOLO for the offline comparison.

## 5. Images and whole video attempts  (2:40, about 50 s, 85 words)

**Khagendra:** We didn't train only on images. Our first dataset has one thousand labeled images for A and B v2. Separately, we hand-curated eighty-eight attempts from public dog-training videos. We labeled every sampled frame with posture, and each attempt with a verdict and time to target. Sixty-two whole attempts trained v3. We split by source video so frames from one source aren't scattered between training and testing. The video set is uneven. Down dominates. Sit has only ten attempts. The held-out test has no UNCERTAIN examples.

## 6. Mobile application  (3:30, about 45 s, 84 words)

*[hand to Arnav]*

**Arnav:** We have one screen with a live preview, the dog's box and posture, command pickers, START and STOP. C and A run on the phone. A time-based state machine with 21 unit tests decides the verdict without the network. The result card shows v3's whole-attempt review, Model B's frame check and a coaching tip. We log every attempt. These screenshots are from the Android emulator replaying a video with the earlier Model B. The supplement video shows our current build on a physical phone.

## 7. Evaluation and results  (4:15, about 55 s, 129 words)

*[hand to Khagendra]*

**Khagendra:** We tested each model on held-out images first, then the whole app. On the 235 test images, Model A got 74.9 percent. Model B got 89.4 percent against 88.1 for its base. That's three more photos, mostly from fewer non-answers. Model B v3 tied its base, 13 of 15. Its live review path is checked against the deployed backend on held-out attempts.

**Arnav:** For the whole system, we replayed project clips through the app on the Android emulator with the earlier Model B. Four of five attempts gave the expected verdict. A re-run with the current model also gave SUCCESS. Models C and A take about 94 to 149 milliseconds per frame on the emulator. The supplement video shows the current build, with the v3 review, on a physical phone.

## 8. Failures and lessons learned  (5:10, about 45 s, 120 words)

*[hand to Khagendra]*

**Khagendra:** Model A reads some standing dogs as sitting: 11 of 49 test images. In the emulator, it read the Stand clip's dog as sitting, so the attempt never started. Model B gets only 38 of 62 walking photos right. Most misses read as standing. Our data is stock photos and public videos, not our own dogs. The phone test is one supplement recording, not a measurement study. We learned to judge the whole attempt, not one photo. We keep the verdict on the phone. The cloud reviews it without overwriting it. We also learned to measure before choosing. The whole frame beat the detector crop for Model A. Next, we'll build our own video dataset and test with real dogs.

## 9. Who did what  (5:55, about 20 s, 37 words)

**Khagendra:** I built the datasets, trained Model A, fine-tuned Gemini and set up the backend.

**Arnav:** I built the on-device app that runs the three models, its state machine and the report.

**Khagendra:** Thank you. We're happy to take questions.

End of talk: 6:15. Then questions.
