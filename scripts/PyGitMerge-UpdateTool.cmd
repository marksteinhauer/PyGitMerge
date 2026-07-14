@echo off
REM PyGitMerge Update Tool Launcher
REM
REM This script launches the PyGitMerge update tool.
REM Place this script in your PyGitMerge installation directory.

REM Find the Python executable
if exist "python\pythonw.exe" (
    REM Bundled Python (Windows build)
    set PYTHON=python\pythonw.exe
) else if exist "python\python.exe" (
    REM Bundled Python (console version)
    set PYTHON=python\python.exe
) else (
    REM System Python
    set PYTHON=pythonw.exe
)

REM Run the update tool
"%PYTHON%" scripts\update_tool.py

if errorlevel 1 (
    echo.
    echo Error: Could not start update tool
    echo.
    echo Make sure Python and PyQt6 are installed.
    pause
)
