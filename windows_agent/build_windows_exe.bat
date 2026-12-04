@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\activate.bat (
 echo Run setup_windows.bat first.
 exit /b 1
)
call .venv\Scripts\activate
pyinstaller --noconfirm --clean --onedir --name JARVIS_AI --collect-all fastapi --collect-all starlette --collect-all pydantic --collect-all uvicorn --collect-all pyautogui --collect-all psutil --collect-all pycaw --collect-all comtypes --hidden-import pycaw.pycaw --add-data "web;web" app.py
if errorlevel 1 exit /b 1
if not exist dist\JARVIS_AI\config.json copy config.example.json dist\JARVIS_AI\config.json
copy /Y config.example.json dist\JARVIS_AI\config.example.json >nul
copy /Y start_jarvis.bat dist\JARVIS_AI\start_jarvis.bat >nul
copy /Y ..\README_HI.md dist\JARVIS_AI\README_HI.md >nul
echo Build complete: dist\JARVIS_AI\JARVIS_AI.exe
echo Edit dist\JARVIS_AI\config.json and set a strong private token before running.
exit /b 0
