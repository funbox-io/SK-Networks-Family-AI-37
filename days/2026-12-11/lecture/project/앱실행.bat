@echo off
cd /d "%~dp0"
rem Prefer miniconda Python (streamlit, pywebview are installed there).
rem launcher.py starts the streamlit server with the same Python.
if exist "%USERPROFILE%\miniconda3\pythonw.exe" (
    start "" "%USERPROFILE%\miniconda3\pythonw.exe" launcher.py
    exit /b
)
where pyw >nul 2>nul
if %errorlevel%==0 (
    start "" pyw launcher.py
    exit /b
)
start "" py launcher.py
exit /b
