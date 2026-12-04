@echo off
cd /d "%~dp0"
where gradle >nul 2>nul
if errorlevel 1 (
 echo Install Android Studio and its Android SDK first.
 echo Open this folder in Android Studio, sync Gradle, then Build ^> Build APK(s).
 pause
 exit /b 1
)
gradle assembleDebug
echo APK: app\build\outputs\apk\debug\app-debug.apk
pause
