@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python environment...
  py -m venv .venv
)
.venv\Scripts\python.exe -m pip install --quiet --disable-pip-version-check Pillow
if errorlevel 1 (
  echo Could not install Pillow. Check your internet connection.
  pause
  exit /b 1
)
.venv\Scripts\python.exe redbox_bot.py
if errorlevel 1 pause
