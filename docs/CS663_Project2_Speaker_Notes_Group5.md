# Speaker notes: CS663 Project 2 final presentation, Group 5

The slot is 10 minutes including questions. The script is 1013 words, about 7 min 48 s read at 130 words a minute. The slide budgets add up to 7 min 40 s to allow for a slower pace and slide changes, which still leaves about 2 min 20 s for questions. Rehearse once with a timer.

**Who speaks:** Khagendra opens and carries the main talk (slides 1, 3-5, 7 first half, 8, and the closing line). Arnav takes the problem setup (slide 2), the app (slide 6), the whole-system half of slide 7, and his own line on slide 9. Handoff cues are marked in brackets.

## 1. Title  (0:00, about 10 s, 14 words)

**Khagendra:** We're Group 5, Arnav and Khagendra. Our project is called the Dog Training Assistant.

## 2. Problem and users  (0:10, about 45 s, 85 words)

*[hand to Arnav]*

**Arnav:** When training a dog, the hard part is catching exactly when it breaks a sit, down or stay. We miss that moment, so the reward comes late. One photo can't show if the dog held the command. We need to watch the whole attempt. Our users are dog owners and amateur trainers. They prop the phone up facing the dog, pick a command, wait for READY, then tap START. The phone speaks and vibrates the result, so they can keep their eyes on the dog.

## 3. Fast phone judgment + video-attempt review  (0:55, about 75 s, 205 words)

*[hand to Khagendra]*

**Khagendra:** First, a dog stands in front of the phone. Model C finds the dog and draws a box around it. C's job is not to help A read the posture. Its job is to say: yes, there is a dog here, so the posture reading counts. Without C, the app would read postures from an empty room. The box also shows the user that the app sees the dog. Then Model A reads the dog's posture from the whole picture. We tried using just the picture inside the box. That worked worse. The READY gate makes the app wait for the dog's starting pose before START works. Once the attempt starts, timing rules watch the posture over time. They give a verdict. That's the app's final answer: SUCCESS, EARLY_BREAK, or UNCERTAIN. The phone says it right away. After that, frames from the attempt go to the cloud. These are individual pictures from the video. Our video-trained Gemini v3 reviews the whole attempt. It gives its own judgment and a coaching note. Both appear on the result card. The review can disagree with the phone. But it cannot change the phone's verdict. The older photo-trained v2 still checks single frames and can help the READY gate.

## 4. Different models, different jobs  (2:10, about 60 s, 132 words)

**Khagendra:** This slide has five rows, but our attempt needs three jobs: find the dog, read its posture, and review what happened. First, Model C finds the dog. It's pretrained, meaning we didn't train it. EfficientDet runs in the app. YOLO was only an offline comparison. Then Model A reads posture on the phone. We trained it on 626 images. After that, Model B helps review. Its v2 version checks single images in the cloud. Its v3 version reviews a whole attempt. We fine-tuned both, meaning we trained them further on our own data. v3 tied its base model, the original model before our training. This was on fifteen held-out attempts: test data it never saw in training. So we don't claim v3 is more accurate. The exact scores are on the slide.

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

**Khagendra:** An attempt can go wrong before it starts. First, Model A can mistake standing for sitting. That happened in 11 of 49 standing test images. In one emulator clip, the dog was read as sitting. So the attempt never started. Then there's movement. Model B got only 38 of 62 walking photos right. Most misses were read as standing. One photo cannot show movement. Our data comes from stock photos and public videos. It isn't from our own dogs. Our real-phone test is one supplement recording. It isn't a large measurement study. After that testing, we learned to judge the whole attempt. Keep the verdict on the phone. Let the cloud review it without overwriting it. We also learned to measure before choosing. The whole picture beat the dog-box crop for Model A. At the end, our next step would be collecting our own video dataset and testing with real dogs.

## 9. Who did what  (7:20, about 20 s, 37 words)

**Khagendra:** I built the datasets, trained Model A, fine-tuned Gemini and set up the backend.

**Arnav:** I built the on-device app that runs the three models, its state machine and the report.

**Khagendra:** Thank you. We're happy to take questions.

End of talk: 7:40. Then questions.
