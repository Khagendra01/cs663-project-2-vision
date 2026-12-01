# Speaker notes: CS663 Project 2 final presentation, Group 5

The slot is 10 minutes including questions. The script is 974 words, about 7 min 30 s read at 130 words a minute. The slide budgets add up to 7 min 40 s to allow for a slower pace and slide changes, which still leaves about 2 min 20 s for questions. Rehearse once with a timer.

**Who speaks:** Khagendra opens and carries the main talk (slides 1, 3-5, 7 first half, 8, and the closing line). Arnav takes the problem setup (slide 2), the app (slide 6), the whole-system half of slide 7, and his own line on slide 9. Handoff cues are marked in brackets.

## 1. Title  (0:00, about 10 s, 14 words)

**Khagendra:** We're Group 5, Arnav and Khagendra. Our project is called the Dog Training Assistant.

## 2. Problem and users  (0:10, about 45 s, 85 words)

*[hand to Arnav]*

**Arnav:** When training a dog, the hard part is catching exactly when it breaks a sit, down or stay. We miss that moment, so the reward comes late. One photo can't show if the dog held the command. We need to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY, then tap START. The phone speaks and vibrates the result, so they can keep their eyes on the dog.

## 3. Fast phone judgment + video-attempt review  (0:55, about 75 s, 160 words)

*[hand to Khagendra]*

**Khagendra:** A dog is in front of the phone. First, we confirm a dog is in view. Model C finds it and draws a box, so the user sees the app sees it. Model A reads posture. It always picks one of four postures, even in an empty room. We use C so A's reading only counts when a dog is there. A reads the whole picture. We tested cropping to the box, and it did worse. Our READY gate waits for the dog's starting pose before START works. Timing rules track posture over time and give SUCCESS, EARLY_BREAK, or UNCERTAIN. The phone speaks the verdict right away. Then we send frames to the cloud. Our video-trained Gemini v3 reviews the whole attempt and gives its own judgment and a coaching note. Both appear on the result card. The review can disagree, while the phone's verdict stays. Our older photo-trained v2 still checks single frames and can help the READY gate.

## 4. Different models, different jobs  (2:10, about 60 s, 138 words)

**Khagendra:** The five rows on this slide cover three jobs in our attempt: find the dog, read its posture, and review what happened. First, Model C finds the dog. We used a pretrained model with its existing training. EfficientDet runs in the app. We used YOLO for an offline comparison. Then Model A reads posture on the phone. We trained it on 626 images. After that, Model B helps review. Its v2 version checks single images in the cloud. Its v3 version reviews a whole attempt. We fine-tuned both, meaning we trained them further on our own data. v3 tied its base model, the original model before our training. This was on fifteen held-out attempts: test data it never saw in training. So both versions had the same accuracy in this test. The exact scores are on the slide.

## 5. Images and whole video attempts  (3:10, about 55 s, 115 words)

**Khagendra:** To teach these models, we used two datasets. First, we used one thousand labeled images to train Model A and Model B v2. Then we collected eighty-eight dog-training attempts from public videos. We labeled them by hand. Follow one attempt through that process. First, we marked the posture in every frame we sampled. Then we marked the final verdict. We also marked when the dog reached the target. After that, sixty-two attempts went into training v3. We split the data by source video. So test attempts came from videos the model never saw. At the end, the set was uneven. Most attempts were Down. Only ten were Sit. The test set had no UNCERTAIN examples.

## 6. Mobile application  (4:05, about 55 s, 121 words)

*[hand to Arnav]*

**Arnav:** The attempt happens on one screen. First, the live preview shows the dog's box and posture. There are command pickers and START and STOP buttons. Then Models C and A run on the phone itself. Timing rules decide the verdict without internet. We checked those rules with 21 unit tests. After that, the result card shows the v3 review. It also shows Model B's frame check and a coaching tip. At the end, every attempt is saved as a log file. These screenshots show an emulator: a fake phone running on a computer. It replayed a video with the earlier Model B. The supplement video is a second short video we recorded on a real phone. It shows the current app.

## 7. Evaluation and results  (5:00, about 70 s, 153 words)

*[hand to Khagendra]*

**Khagendra:** Three results matter as we follow the attempt. First, Model A reads posture. It scored 74.9 percent on 235 held-out test images. Then Model B checks photos. It scored 89.4 percent against 88.1 for its base model. That's only three more photos correct. The main reason was fewer non-answers after our training. After that comes the whole-attempt review. v3 tied its base model at 13 of 15. We also checked its live review connection against the deployed server using held-out attempts.

**Arnav:** At the end, we tested the whole app. We replayed our project clips on the emulator with the earlier Model B. Four of five attempts gave the expected verdict. A re-run with the current model also gave SUCCESS. The phone models took about 94 to 149 milliseconds per frame on the emulator. The supplement video shows the current build on a real phone. The rest of the numbers are on the slide.

## 8. Failures and lessons learned  (6:10, about 70 s, 151 words)

*[hand to Khagendra]*

**Khagendra:** An attempt can go wrong before it starts. First, Model A can mistake standing for sitting. That happened in 11 of 49 standing test images. In one emulator clip, the dog was read as sitting. So the attempt never started. Then there's movement. Model B got only 38 of 62 walking photos right. Most misses were read as standing. One photo cannot show movement. Our data comes from stock photos and public videos. Testing with our own dogs is still ahead of us. Our phone testing is limited to one supplement recording, so larger measurements are still ahead too. What we learned: judge the whole attempt over time. Keep the verdict on the phone and add the cloud review alongside it. And measure before choosing: the whole frame beat the detector crop for Model A. Next, we would collect our own video dataset and test with real dogs. tokens used 2,270

## 9. Who did what  (7:20, about 20 s, 37 words)

**Khagendra:** I built the datasets, trained Model A, fine-tuned Gemini and set up the backend.

**Arnav:** I built the on-device app that runs the three models, its state machine and the report.

**Khagendra:** Thank you. We're happy to take questions.

End of talk: 7:40. Then questions.
