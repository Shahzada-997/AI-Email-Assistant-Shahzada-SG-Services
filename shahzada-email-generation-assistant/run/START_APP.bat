@echo off
cd /d "%~dp0.."
title Shahzada Email Assistant

echo.
echo ============================================================
echo   SHAHZADA EMAIL ASSISTANT - START APP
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

echo Installing/checking packages...
%PY_CMD% -m ensurepip --upgrade >nul 2>&1
%PY_CMD% -m pip install -r requirements.txt --quiet
if %ERRORLEVEL% NEQ 0 (
  echo [ERROR] Package install failed.
  echo Try manually: py -m pip install -r requirements.txt
  pause
  exit /b 1
)

echo.
echo Starting app at http://localhost:8501
echo You can paste your API key in the sidebar.
echo To save a key for report generation, use setup\API_KEY_SETUP.bat or the app save button.
echo.
%PY_CMD% -m streamlit run app\main.py
pause
