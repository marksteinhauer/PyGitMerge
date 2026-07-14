@echo off
REM PyGitMerge Training Repository Creator
REM
REM This script creates training repositories for learning PyGitMerge.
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

REM Run the training repo creator
"%PYTHON%" scripts\create_training_repos.py

if errorlevel 1 (
    echo.
    echo Error: Could not start training repo creator
    echo.
    echo Make sure Python and PyQt6 are installed.
    pause
)
