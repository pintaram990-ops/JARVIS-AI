@echo off
cd /d "%~dp0"
py -3.11 --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.11+ not found. Install 64-bit Python from python.org and enable Add to PATH.
  pause
  exit /b 1
)
py -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist config.json copy config.example.json config.json
echo Setup complete. First launch will generate a private pairing token in pairing_token.txt.
pause
