# Old v1 Android app (copy; not the current app)

This folder is the v1 Android app from the Week 11 Cloud Run lab (Nov 2026,
package `com.cs663.dogbackend`): pick or take one photo, type a prompt, and
compare the base and fine-tuned Gemini answers from the backend. It has no
on-device models. `app-debug.apk` here is that old v1 build.

The current app is in the app repo (repo 1, GitHub B):
https://github.com/Khagendra01/cs663-project-2-app, folder `android-app/`.
That app runs Model C (EfficientDet-Lite0) and Model A (`model_a.tflite`) on
the phone at up to about 5 fps, judges the attempt with a time-based state
machine, and then asks Model B (fine-tuned Gemini) to check the decisive
frames. Its README has the build steps, the code description and the test
results. Build it from source there; do not install the APK in this folder.

`rebuild-apk.sh` uses the paths of the machine this copy was first built on
and is kept only as a record.
