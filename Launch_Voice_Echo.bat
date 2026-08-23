@echo off
title Echo Voice Assistant
echo ===================================================
echo        Echo AI - Continuous Voice Listening Mode
echo ===================================================
echo.
echo Make sure your microphone and speakers are connected.
echo Echo will listen to your voice and speak back to you!
echo.
cd /d "C:\Users\Administrator\OneDrive\Desktop\Echo-base"
"C:\Users\Administrator\OneDrive\Desktop\Echo-base\venv\Scripts\python.exe" 02-echo/main.py --voice
pause
