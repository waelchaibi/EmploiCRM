@echo off
REM Virtual Environment Setup for RH EMPLOI Platform
REM Run this script once to set everything up

echo.
echo ====================================================================
echo RH EMPLOI Platform - Virtual Environment Setup
echo ====================================================================
echo.

cd /d C:\Users\waelc\Desktop\dev\EmploiCRM

REM 1. Create virtual environment
echo [1/4] Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment created

REM 2. Activate virtual environment
echo.
echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo ✓ Virtual environment activated

REM 3. Upgrade pip
echo.
echo [3/4] Upgrading pip...
python -m pip install --upgrade pip
echo ✓ pip upgraded

REM 4. Install dependencies
echo.
echo [4/4] Installing dependencies from requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ All dependencies installed

echo.
echo ====================================================================
echo ✅ SETUP COMPLETE!
echo ====================================================================
echo.
echo Next step: Run the app with:
echo   streamlit run app.py
echo.
echo Or activate venv manually:
echo   venv\Scripts\activate.bat
echo.
pause
