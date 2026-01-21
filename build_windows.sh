#!/bin/bash
# Build script for creating Windows executable of Dutch Pronunciation Tool
# This can be run on macOS/Linux with Wine or cross-compilation tools

set -e

echo "========================================"
echo "Dutch Pronunciation Tool - Windows Build"
echo "========================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.9+ from https://www.python.org/"
    exit 1
fi

echo "Step 1: Creating virtual environment..."
if [ ! -d "build_env" ]; then
    python3 -m venv build_env
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi

echo ""
echo "Step 2: Activating virtual environment..."
source build_env/bin/activate

echo ""
echo "Step 3: Upgrading pip..."
python -m pip install --upgrade pip

echo ""
echo "Step 4: Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "Step 5: Installing PyInstaller..."
pip install pyinstaller

echo ""
echo "Step 6: Cleaning previous builds..."
rm -rf build dist __pycache__

echo ""
echo "Step 7: Building executable with PyInstaller..."
pyinstaller dutch_pron_tool.spec --clean

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "Build completed successfully!"
    echo "========================================"
    echo ""
    echo "The executable is located at:"
    echo "  dist/DutchPronunciationTool.exe"
    echo ""
    echo "To run the application:"
    echo "  1. Copy the dist folder to a Windows machine"
    echo "  2. Double-click DutchPronunciationTool.exe"
    echo "  3. A browser window will open automatically"
    echo ""
    echo "Note: The first run may take a moment to start."
    echo "========================================"
else
    echo ""
    echo "ERROR: Build failed!"
    exit 1
fi
