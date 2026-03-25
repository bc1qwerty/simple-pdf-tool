@echo off
echo ============================================
echo  Simple PDF Tool - Windows Build
echo ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Install from https://python.org
    echo         Check "Add Python to PATH" during install.
    pause
    exit /b 1
)

:: Install dependencies
echo [1/3] Installing dependencies...
pip install customtkinter pypdf pyinstaller --quiet

:: Build
echo [2/3] Building exe...
python build.py

:: Done
echo.
echo [3/3] Done!
echo.
if exist "dist\SimplePDFTool.exe" (
    echo  Output: dist\SimplePDFTool.exe
    echo  This is a portable exe - no installation needed.
    echo  Just copy and run anywhere.
) else (
    echo  [ERROR] Build failed. Check the output above.
)
echo.
pause
