@echo off
title Launch Echo Assistant
echo ===================================================
echo        Starting Echo AI Voice & Desktop Assistant
echo ===================================================

:: Step 1: Start FastAPI Backend Server in a new window
echo [1/3] Starting FastAPI Backend Core...
cd /d "C:\Users\Administrator\OneDrive\Desktop\Echo-base\02-echo"
start "Echo Backend Server" "C:\Users\Administrator\OneDrive\Desktop\Echo-base\venv\Scripts\python.exe" main.py

:: Step 2: Start Vite React Frontend Dev Server in a new window
echo [2/3] Starting React Vite Frontend...
cd /d "C:\Users\Administrator\OneDrive\Desktop\Echo-base\frontend"
start "Echo Frontend Dev Server" cmd /k "npm run dev"

:: Step 3: Wait 3 seconds for servers to initialize and open UI in default browser
echo [3/3] Launching Web Interface...
timeout /t 3 /nobreak >nul
start "" "http://localhost:5173"

echo ===================================================
echo Echo is now running!
echo ===================================================
exit
