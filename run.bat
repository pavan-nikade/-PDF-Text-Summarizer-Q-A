@echo off
REM PDF Summarizer & Q&A Generator - Quick Start Batch Script for Windows

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║                                                                ║
echo ║  📄 PDF Text Summarizer ^& Q/A Generator                      ║
echo ║  Quick Start Script                                           ║
echo ║                                                                ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        echo Make sure Python 3.8+ is installed and in PATH
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
)

REM Activate virtual environment
echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update dependencies
echo.
echo Installing dependencies...
pip install --upgrade pip -q
pip install -r requirements.txt -q

if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

echo Dependencies installed successfully!

REM Run the application
echo.
echo ════════════════════════════════════════════════════════════════
echo Starting PDF Summarizer & Q/A Generator...
echo.
echo The application will open in your default browser.
echo If not, visit: http://localhost:8501
echo.
echo Press CTRL+C to stop the server
echo ════════════════════════════════════════════════════════════════
echo.

streamlit run app.py

REM Keep window open if there's an error
if %errorlevel% neq 0 (
    echo.
    echo ERROR: Application failed to start
    pause
    exit /b 1
)
