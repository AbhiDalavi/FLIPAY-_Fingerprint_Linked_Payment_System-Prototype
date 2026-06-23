@echo off
title Fingerprint Payment System
color 0A

echo.
echo ================================================
echo    FINGERPRINT PAYMENT SYSTEM PROTOTYPE
echo ================================================
echo.
echo Starting the system...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7 or higher
    pause
    exit /b 1
)

REM Check if required packages are installed
python -c "import flask, serial" >nul 2>&1
if errorlevel 1 (
    echo Installing required packages...
    pip install Flask==2.3.3 pyserial==3.5
    if errorlevel 1 (
        echo ERROR: Failed to install required packages
        pause
        exit /b 1
    )
)

REM Start the main application
echo.
echo All checks passed. Starting the application...
echo.
python main.py

pause
