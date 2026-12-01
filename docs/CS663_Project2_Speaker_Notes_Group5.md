# Speaker notes: CS663 Project 2 final presentation, Group 5

The slot is 10 minutes including questions. The script is 741 words, about 5 min 42 s read at 130 words a minute. The slide budgets add up to 6 min 15 s to allow for a slower pace and slide changes, which still leaves about 3 min 45 s for questions. Rehearse once with a timer.

Suggested split (change freely): Arnav on slides 1-3 and 6-7, Khagendra on slides 4-5 and 8, and each of you says your own line on slide 9. That is three handoffs.

## 1. Title  (0:00, about 10 s, 15 words)

Hi, we are Group 5, Arnav and Khagendra. Our project is the Dog Training Assistant.

## 2. Problem and users  (0:10, about 45 s, 87 words)

When you train a dog, the hard part is seeing the exact moment it breaks a sit, down or stay, so the reward often comes late. One photo cannot tell you whether the dog held the command; you have to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY and tap START. The phone then speaks and vibrates the result, so the trainer can keep their eyes on the dog.

## 3. Fast phone judgment + video-attempt review  (0:55, about 55 s, 96 words)

These are separate models with different jobs. C finds a candidate dog, and its presence gate decides whether A's posture reading counts. A still receives the whole frame because cropping reduced accuracy in our experiment. The timing rules produce the phone's verdict. We also send ordered frames from the attempt to our video-trained Gemini v3. Its judgment and coaching appear separately on the result card. It can expose a disagreement, but it cannot overwrite the phone's result. The existing photo-trained v2 model still checks decisive frames and can help the READY gate before an attempt starts.

## 4. Different models, different jobs  (1:50, about 50 s, 64 words)

A is our fast posture model. B has two versions with different inputs: v2 reads individual images, and v3 reads a sequence from one attempt. We hand-curated the video attempts and fine-tuned v3 on them. v3 tied its base on fifteen held-out attempts, so we are not claiming an accuracy gain. C is pretrained. EfficientDet runs in the app; YOLO was our offline comparison.

## 5. Images and whole video attempts  (2:40, about 50 s, 89 words)

Our training was not images only. The first dataset has one thousand labeled images and trains A and B v2. Separately, we hand-curated eighty-eight attempts from public dog-training videos. We labeled every sampled frame with posture and each attempt with a verdict and time to target. Sixty-two whole attempts trained v3. We split by source video so frames from one source would not be scattered between training and testing. The video set is uneven: Down dominates, Sit has only ten attempts, and the held-out test has no UNCERTAIN examples.

## 6. Mobile application  (3:30, about 45 s, 90 words)

One screen shows the live preview with the dog's box and posture, the command pickers and START and STOP. Models C and A run on the phone, and a time-based state machine with 21 unit tests decides the verdict without the network. Then the result card shows the v3 whole-attempt review, Model B's frame check and a coaching tip, and every attempt is logged. These screenshots are from the Android emulator replaying a video with the earlier Model B; the supplement video shows the current build on a physical phone.

## 7. Evaluation and results  (4:15, about 55 s, 140 words)

We tested each model on held-out images first, then the whole app. On the 235 test images Model A got 74.9 percent, and Model B 89.4 percent against 88.1 for its base, a gain of three photos that comes mostly from fewer non-answers. Model B v3 tied its base, 13 of 15, and its live review path is checked against the deployed backend on held-out attempts. For the whole system we replayed our project clips, which are not held out, through the app on the Android emulator with the earlier Model B, and four of five attempts gave the expected verdict; a re-run with the current model also gave SUCCESS. Models C and A take about 94 to 149 milliseconds per frame on the emulator. The supplement video shows the current build, with the v3 review, on a physical phone.

## 8. Failures and lessons learned  (5:10, about 45 s, 122 words)

Model A reads some standing dogs as sitting, 11 of 49 test images, and in the emulator the Stand clip's dog was read as sitting, so the attempt never started. Model B gets only 38 of 62 walking photos right; most misses are read as standing. Our data is stock photos and public videos, not our own dogs, and the phone test is one supplement recording, not a measurement study. The lessons: judge the whole attempt, not one photo; keep the verdict on the phone and let the cloud review it without overwriting it; and measure before choosing, since the whole frame beat the detector crop for Model A. Next we would build our own video dataset and test with real dogs.

## 9. Who did what  (5:55, about 20 s, 38 words)

Khagendra built the datasets, trained Model A, fine-tuned Gemini and set up the backend. Arnav built the on-device app that runs the three models, its state machine and the report. Thank you, we are happy to take questions.

End of talk: 6:15. Then questions.
