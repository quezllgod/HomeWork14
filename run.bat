@echo off
setlocal
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m src %*
) else (
    python -m src %*
)
exit /b %errorlevel%
