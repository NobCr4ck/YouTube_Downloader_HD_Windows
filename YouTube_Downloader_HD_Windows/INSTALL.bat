@echo off
title Install YouTube Downloader HD
cd /d "%~dp0"
echo Installing required Python package...
py -m pip install --upgrade pip
py -m pip install --upgrade yt-dlp
if errorlevel 1 (
  echo.
  echo Installation failed. Make sure Python is installed and added to PATH.
  pause
  exit /b 1
)
echo.
echo Installation complete. You can now run RUN.bat.
pause
