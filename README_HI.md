# JARVIS AI Advanced — Windows + Android

Target devices: Windows 10/11 64-bit and Android 8+ (tested build required on your actual devices).
This is an advanced, security-conscious companion implementation. It is not a universal unrestricted remote-control product.

## What is implemented
- Authenticated Windows local-network agent (FastAPI).
- Android companion app with Hindi speech recognition and PC pairing.
- Windows app launching, lock screen, approved text typing, browser search, screenshot capture (PC-side), and system volume control (pycaw).
- Authenticated Windows Start Menu app discovery and launch using exact installed shortcut names (`/apps`, `app kholo: <name>`).
- Android Hindi text-to-speech reads command results aloud.
- Explicit approval required for typing text and locking the PC.
- Fixed command registry; no arbitrary shell execution endpoint.
- Local command audit log.
- Optional Ollama local AI intent parsing (tries local model first); optional OpenAI-compatible API fallback.

## Windows installation
1. Install Python 3.11+ (64-bit).
2. Extract this ZIP.
3. Open `windows_agent` folder; type `cmd` in File Explorer address bar.
4. Run:
   ```
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   copy config.example.json config.json
   ```
5. First launch automatically creates a random private pairing token in `pairing_token.txt` and `config.json`. Keep this file private; do not send it to anyone.
6. Run `python app.py` (or `start_jarvis.bat`).
7. Keep the PC and phone on the same trusted Wi-Fi. Run `ipconfig` and note the IPv4 address.
8. Windows Firewall: allow Python/JARVIS only on Private networks. Do not expose port 8765 to the public internet.

## Android installation
1. Install Android Studio (current stable).
2. Open the `android_app` folder.
3. Let Gradle sync; use JDK 17.
4. Connect the phone with USB debugging enabled, then Run.
5. Enter PC IPv4 and the same token in JARVIS.
6. Tap Test connection, then use Speak or enter a command.
7. Phone-local app commands explicitly start with `phone` or `mobile`, e.g. `phone whatsapp kholo`, `mobile settings kholo`, `phone camera kholo`. Other commands are sent to the paired Windows PC.

Android speech recognition may use the device's configured speech provider and may need internet. Offline speech availability depends on installed language packs.

## Supported voice/text commands (starter registry)
- `chrome kholo`
- `notepad kholo`
- `calculator kholo`
- `file explorer kholo`
- `task manager kholo`
- `edge kholo`
- `excel kholo` / `word kholo`
- `whatsapp kholo`
- `downloads kholo` / `settings kholo`
- `google par bags search karo`
- `text type karo: ...` (requires explicit approval in request)
- `computer lock karo` (requires explicit approval)
- `screenshot lo` (requires one-time approval; saved on PC under `captures/`)
- `volume 40` (sets Windows system volume when pycaw is installed)
- `app kholo: <exact Start Menu app name>` (launches an exact Windows Start Menu shortcut; use Installed apps in dashboard/phone to list names)

Approval checkbox in the Android app is one-shot and resets after each command.

## Safety and limitations
- Pairing token is a shared secret. Do not share it.
- This starter uses HTTP on the local Wi-Fi only, not TLS. Never port-forward it or use it on public Wi-Fi.
- Android Accessibility is optional and intentionally does not scrape screen contents or click arbitrary controls. Android requires the user to enable accessibility manually, and some apps block automation.
- Calls, SMS, WhatsApp sending, payments, OTPs, password extraction, covert monitoring, and unrestricted file deletion are not implemented.
- WhatsApp workflows should use the official WhatsApp Business Platform and opt-in templates where required.
- Before typing, locking, or other sensitive actions, the client must send `approved: true`.
- You must test this on your own PC and phone; I cannot certify compatibility without running it on those devices.

## Offline/online AI setup
1. Install Ollama for Windows from `https://ollama.com/download`.
2. Run `install_local_ai.bat` inside `windows_agent` to download `qwen2.5:3b` (large download; allow disk space). This is the offline intent model after download.
3. JARVIS tries local Ollama first. If Ollama is not running or the model is unavailable, the fixed Hinglish rules still work.
4. Optional online AI: set `online_ai.enabled` to `true` in `config.json`; set the API key only as a Windows environment variable named `OPENAI_API_KEY` (or change `api_key_env`). Restart JARVIS. Never put the key in source code or send it in chat.
5. The AI can select only the fixed safe action list. It cannot execute shell commands, delete files, read passwords, or send messages.
6. Do not expose Ollama's local API or JARVIS port to the public internet.


## Local dashboard
After starting the Windows agent, open `http://127.0.0.1:8765` on the PC. On phone use `http://PC-IP:8765` only on trusted Wi-Fi. Enter the same token and send allowlisted commands.

## Optional tests
Inside `windows_agent` with virtual environment active run `pytest -q`. Current source test suite: 20 checks (run on the supplied Python environment).

## Build Windows EXE
Run `setup_windows.bat`, then run `build_windows_exe.bat`. On first launch, JARVIS generates a random token and writes it to `pairing_token.txt`. The EXE folder is `dist/JARVIS_AI/`. Test on your Windows machine; signing and installer packaging are separate release steps.

## Build Android APK
Open `android_app` in Android Studio with JDK 17 and Android SDK 35 installed. Select Build > Build Bundle(s) / APK(s) > Build APK(s). Output is normally `app/build/outputs/apk/debug/app-debug.apk`. For a distributable release, create and protect your own signing key and build a signed release APK.

## AI engine note
This release includes a safe command/intent router, not a general autonomous LLM. Ollama and online model APIs require separate installation/credentials and a permission-gated tool layer; no API secret is embedded. Do not paste API keys into source files or share them.


## Release build scripts
- Windows app: `windows_agent/build_windows_exe.bat` (includes PyAutoGUI, psutil, pycaw and comtypes)
- GitHub Actions: `.github/workflows/build.yml` can build Windows EXE/Setup and Android debug APK on hosted runners after the project is pushed to a GitHub repository.
- Windows installer: compile `windows_agent/JARVIS_AI_Installer.iss` with Inno Setup 6 after the EXE folder exists
- Android APK: open `android_app` in Android Studio and follow `android_app/BUILD_APK_HI.md`
- This development environment is Linux without Windows or Android SDK toolchains, so it cannot truthfully produce device-native Windows EXE/Setup or Android APK files here.


## One-click cloud build (EXE + Setup + APK)
Aapke paas Windows/Android build toolchain na ho to GitHub Actions use karein:
1. ZIP extract karein aur poora `JARVIS_AI_Advanced` folder apne GitHub repository ke root mein upload/push karein.
2. GitHub repository mein Actions tab kholein; workflow `Build JARVIS AI` select karein.
3. `Run workflow` dabayein. Windows runner EXE + Inno Setup installer banata hai; Ubuntu runner Android debug APK banata hai.
4. Workflow green hone ke baad run ke neeche Artifacts section se `JARVIS-AI-Windows-EXE-and-Setup` aur `JARVIS-AI-Android-Debug-APK` download karein.
5. Debug APK testing ke liye hai. Public distribution se pehle apni release signing key se signed APK banayein.

GitHub Actions build ko run karne ke liye aapka GitHub account/repository aur aapki taraf se `Run workflow` action zaroori hai. Yeh ZIP akela bina build runner ke EXE/APK binaries nahi banata.
