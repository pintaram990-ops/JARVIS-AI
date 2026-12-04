# Windows EXE aur Setup banane ke steps

1. Windows 10/11 64-bit par Python 3.11 install karein.
2. `setup_windows.bat` run karein.
3. `config.json` mein strong private token set karein.
4. `build_windows_exe.bat` run karein. Isse `dist/JARVIS_AI/JARVIS_AI.exe` banega. Build mein `pycaw`/`comtypes` audio-volume support ke liye include hote hain.
5. Setup installer ke liye Inno Setup 6 install karein aur `JARVIS_AI_Installer.iss` ko Inno Setup mein compile karein. Output `installer_output/JARVIS_AI_Setup.exe` hoga.
6. Installer ko apne PC par test karein; unknown sources se aaya unsigned installer Windows SmartScreen warning dikha sakta hai.
