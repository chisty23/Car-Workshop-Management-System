@echo off
title Car Workshop Management System - Starter
color 0B

:: Ensure we are in the root project folder regardless of where the batch file was clicked from
cd /d "%~dp0"

echo ===============================================================================
echo                CAR WORKSHOP MANAGEMENT SYSTEM - LAUNCHER
echo ===============================================================================
echo [INFO] Locating Python environment...

:: 1. Check local virtual environment in root (env)
if exist "%~dp0env\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0env\Scripts\python.exe"
    goto :PYTHON_FOUND
)

:: 2. Check virtual environment in car_workshop\env
if exist "%~dp0car_workshop\env\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0car_workshop\env\Scripts\python.exe"
    goto :PYTHON_FOUND
)

:: 3. Check virtual environment in .venv
if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
    goto :PYTHON_FOUND
)

:: 4. Check system Python
python --version >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set "PYTHON_EXE=python"
    goto :PYTHON_FOUND
)

:: 5. Check Windows Python Launcher 'py'
py -3 --version >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set "PYTHON_EXE=py -3"
    goto :PYTHON_FOUND
)

py --version >nul 2>&1
if %ERRORLEVEL% equ 0 (
    set "PYTHON_EXE=py"
    goto :PYTHON_FOUND
)

:: If no Python is found:
color 0C
echo.
echo [ERROR] Python was not detected on this system!
echo Please install Python 3.10+ from https://www.python.org/downloads/
echo Make sure to check "Add Python to PATH" during installation.
echo.
set /p OPEN_BROWSER="Would you like to open python.org now? (Y/N): "
if /i "%OPEN_BROWSER%"=="Y" start https://www.python.org/downloads/
pause
exit /b 1

:PYTHON_FOUND
echo [OK] Python found: %PYTHON_EXE%

:: Check if Django is installed in selected Python environment
"%PYTHON_EXE%" -c "import django" >nul 2>&1
if %ERRORLEVEL% neq 0 (
    color 0E
    echo [WARNING] Dependencies not installed. Installing requirements now...
    "%PYTHON_EXE%" -m pip install -r "%~dp0requirements.txt"
    if %ERRORLEVEL% neq 0 (
        color 0C
        echo [ERROR] Failed to install dependencies. Please check your internet connection.
        pause
        exit /b 1
    )
)

:: Launch the application through smart server manager
"%PYTHON_EXE%" "%~dp0start_server.py"

if %ERRORLEVEL% neq 0 (
    echo.
    echo Server process exited with code %ERRORLEVEL%.
    pause
)
