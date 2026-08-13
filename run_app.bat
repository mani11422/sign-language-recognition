@echo off
title Sign Language Recognition Launcher
echo Starting Sign Language Recognition...
echo.

cd /d "%~dp0project code"

rem 1. Check Microsoft Store Python 3.12
if exist "%LOCALAPPDATA%\Microsoft\WindowsApps\python3.12.exe" (
    echo Launching with Microsoft Store Python 3.12...
    "%LOCALAPPDATA%\Microsoft\WindowsApps\python3.12.exe" Dashboard.py
    goto end
)

rem 2. Check python3.12 in PATH
where python3.12 >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo Launching with python3.12...
    python3.12 Dashboard.py
    goto end
)

rem 3. Check python3 in PATH
where python3 >nul 2>&1
if %ERRORLEVEL% == 0 (
    echo Launching with python3...
    python3 Dashboard.py
    goto end
)

rem 4. Fallback to default python
echo Launching with default python...
python Dashboard.py

:end
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application exited with code %ERRORLEVEL%.
)
pause
