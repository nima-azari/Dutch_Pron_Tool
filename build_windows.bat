@echo off
REM Build script for creating Windows executable of Dutch Pronunciation Tool
REM This script should be run on a Windows machine or in a Windows environment

echo ========================================
echo Dutch Pronunciation Tool - Windows Build
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org/
    pause
    exit /b 1
)

echo Step 1: Creating virtual environment...
if not exist "build_env" (
    python -m venv build_env
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

echo.
echo Step 2: Activating virtual environment...
call build_env\Scripts\activate.bat

echo.
echo Step 3: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 4: Installing dependencies...
pip install -r requirements.txt

echo.
echo Step 5: Installing PyInstaller...
pip install pyinstaller

echo.
echo Step 6: Cleaning previous builds...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "*.spec" del /q *.spec 2>nul

echo.
echo Step 7: Building executable with PyInstaller...
pyinstaller dutch_pron_tool.spec --clean

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build completed successfully!
echo ========================================
echo.
echo The executable is located at:
echo   dist\DutchPronunciationTool.exe
echo.
echo To run the application:
echo   1. Navigate to the dist folder
echo   2. Double-click DutchPronunciationTool.exe
echo   3. A browser window will open automatically
echo.
echo Note: The first run may take a moment to start.
echo ========================================
echo.

pause
