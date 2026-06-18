@echo off
cd /d "%~dp0.."
title Shahzada Email Assistant - Evaluation

echo.
echo ============================================================
echo   SHAHZADA EMAIL ASSISTANT - 10-SCENARIO REPORT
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

if not exist "outputs" mkdir outputs
if not exist ".env" (
  echo No local API key file found.
  echo Opening setup now. Paste your key once, then evaluation will continue.
  echo.
  %PY_CMD% scripts\configure_api.py
  if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] API setup failed or was cancelled.
    pause
    exit /b 1
  )
)

echo Installing/checking packages...
%PY_CMD% -m ensurepip --upgrade >nul 2>&1
%PY_CMD% -m pip install -r requirements.txt --quiet
if %ERRORLEVEL% NEQ 0 (
  echo [ERROR] Package install failed.
  pause
  exit /b 1
)

echo.
echo Running evaluation. This uses the provider/key saved in .env.
echo.
%PY_CMD% scripts\run_evaluation.py
pause
