@echo off
cd /d "%~dp0.."
title Shahzada Email Assistant - API Key Setup

echo.
echo ============================================================
echo   SHAHZADA EMAIL ASSISTANT - LOCAL API KEY SETUP
echo ============================================================
echo.

set PY_CMD=
py --version >nul 2>&1
if %ERRORLEVEL% EQU 0 set PY_CMD=py
if "%PY_CMD%"=="" (
  python --version >nul 2>&1
  if %ERRORLEVEL% EQU 0 set PY_CMD=python
)
if "%PY_CMD%"=="" (
  echo [ERROR] Python not found. Install Python 3.10 or newer.
  pause
  exit /b 1
)

%PY_CMD% scripts\configure_api.py
pause
