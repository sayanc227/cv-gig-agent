@echo off
cd /d "%~dp0"
echo ===================================================
echo Starting CV Freelance Gig Scout Agent...
echo ===================================================

if exist venv\Scripts\python.exe (
    venv\Scripts\python.exe main.py %*
) else (
    python main.py %*
)

pause
