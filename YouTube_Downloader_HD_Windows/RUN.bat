@echo off
title YouTube Downloader HD
cd /d "%~dp0"
py downloader.py
if errorlevel 1 (
  echo.
  echo Could not start. Run INSTALL.bat first and check Python installation.
  pause
)
