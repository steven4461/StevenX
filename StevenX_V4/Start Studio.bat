@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (py -3 launch_studio.py) else (python launch_studio.py)
if errorlevel 1 (
  echo.
  echo Studio could not start. Install Python 3.10 or newer with Tk support.
  pause
  exit /b 1
)
endlocal
