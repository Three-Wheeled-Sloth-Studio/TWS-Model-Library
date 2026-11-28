@echo off
setlocal
cd /d "%~dp0.."
where python >nul 2>nul
if errorlevel 1 (
  echo ERROR: Python 3.11 or newer is required. Service not started.
  pause
  exit /b 1
)
python -m tws_model_library serve
if errorlevel 1 (
  echo ERROR: TWS Model Library stopped or failed to start.
  pause
  exit /b 1
)
endlocal
