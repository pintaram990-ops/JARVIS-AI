# Android APK build

1. Android Studio stable install karein aur JDK 17 select karein.
2. Android SDK Platform 35 aur Build Tools install karein.
3. Android Studio > Open > `android_app` folder.
4. Gradle sync complete hone dein.
5. Build > Build Bundle(s) / APK(s) > Build APK(s).
6. Debug APK: `app/build/outputs/apk/debug/app-debug.apk`.
7. Public distribution ke liye Build > Generate Signed Bundle/APK se apni release key banayein; key ko safe backup karein.

Is development container mein Android SDK/Gradle toolchain maujood nahi thi, isliye APK yahan compile ya device-test nahi hua. Repository push karne par `.github/workflows/build.yml` hosted runner par debug APK bana sakta hai.
