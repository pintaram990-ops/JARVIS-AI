@echo off
cd /d "%~dp0"
if exist JARVIS_AI.exe (
  start "JARVIS AI" JARVIS_AI.exe
) else (
  if not exist .venv\Scripts\activate.bat (
    echo Run setup_windows.bat first.
    pause
    exit /b 1
  )
  call .venv\Scripts\activate
  python app.py
)
