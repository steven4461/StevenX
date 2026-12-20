@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (echo Drag a .sx file onto this batch file. & pause & exit /b 1)
where py >nul 2>nul
if not errorlevel 1 (py -3 main.py "%~1") else (python main.py "%~1")
set RESULT=%ERRORLEVEL%
echo.
echo Program exited with code %RESULT%.
pause
exit /b %RESULT%
