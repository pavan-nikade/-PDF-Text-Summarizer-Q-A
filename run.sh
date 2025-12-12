#!/bin/bash
# PDF Summarizer & Q&A Generator - Quick Start Shell Script for macOS/Linux

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║  📄 PDF Text Summarizer & Q/A Generator                       ║"
echo "║  Quick Start Script                                           ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        echo "Make sure Python 3.8+ is installed"
        exit 1
    fi
    echo "Virtual environment created successfully!"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    echo "Please check your internet connection and try again"
    exit 1
fi

echo "Dependencies installed successfully!"

# Run the application
echo ""
echo "════════════════════════════════════════════════════════════════"
echo "Starting PDF Summarizer & Q/A Generator..."
echo ""
echo "The application will open in your default browser."
echo "If not, visit: http://localhost:8501"
echo ""
echo "Press CTRL+C to stop the server"
echo "════════════════════════════════════════════════════════════════"
echo ""

streamlit run app.py

# Check for errors
if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Application failed to start"
    exit 1
fi
