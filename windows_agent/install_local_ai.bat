@echo off
where ollama >nul 2>nul
if errorlevel 1 (
 echo Ollama is not installed.
 echo Install Ollama for Windows from https://ollama.com/download
 pause
 exit /b 1
)
echo Downloading local model qwen2.5:3b (several GB may be required)...
ollama pull qwen2.5:3b
if errorlevel 1 (
 echo Model download failed. Check internet and disk space.
) else (
 echo Local model ready. Keep Ollama running; JARVIS will try it first.
)
pause
