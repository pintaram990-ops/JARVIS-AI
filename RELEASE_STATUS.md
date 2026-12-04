# JARVIS AI — release status

## Verified in this workspace
- Windows-agent automated tests: 20/20 passed (`pytest -q`).
- Python source imports and FastAPI test client checks pass in this Linux container.
- Android source and Gradle project files are included.
- GitHub Actions workflow is configured to build Windows EXE + Inno Setup installer on a Windows runner and Android debug APK on an Ubuntu runner.
- Windows workflow was corrected to create its required `.venv` before invoking the PyInstaller batch file.

## Not completed here (environment limitation)
- Windows EXE and Setup binaries have not been compiled in this Linux container.
- Android APK has not been compiled because Android SDK/platform tools are not installed here.
- No physical Windows PC or Android handset was available for device testing.
- Therefore this source archive is not represented as a fully compiled/device-certified final release.

## How to obtain binaries
Push the extracted project to a GitHub repository, open Actions, run `Build JARVIS AI`, and download the two artifacts from the successful workflow run. Detailed steps are in `README_HI.md`. The user must initiate this workflow from their GitHub account.

## Security and scope
- Local HTTP pairing is intended only for a trusted private Wi-Fi; do not port-forward or expose it publicly.
- Keep pairing token and AI API keys private.
- Sensitive actions require explicit approval.
- Android Accessibility is limited; it does not secretly scrape screens or click arbitrary controls.
- No OTP/password extraction, covert monitoring, payment execution, unrestricted deletion, or unsolicited bulk messaging.
