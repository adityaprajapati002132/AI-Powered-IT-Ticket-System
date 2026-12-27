@echo off
setlocal
cd /d "%~dp0"
title AI-Powered IT Ticket Management System - Local demo
if exist ".venv\Scripts\python.exe" goto ready
py -3.12 -m venv .venv 2>nul
if exist ".venv\Scripts\python.exe" goto ready
python -m venv .venv
if errorlevel 1 goto fail
:ready
".venv\Scripts\python.exe" start.py
if errorlevel 1 goto fail
exit /b 0
:fail
echo Setup stopped. Check Python 3.12, your internet connection and the error above.
pause
exit /b 1
