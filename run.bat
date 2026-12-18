@echo off
setlocal
cd /d "%~dp0"
set "PY=py -3"
where py >nul 2>nul || set "PY=python"
if not exist ".venv\Scripts\python.exe" (
  %PY% -m venv .venv || goto fail
)
set "PY=.venv\Scripts\python.exe"
%PY% -c "import sys; sys.exit(sys.version_info < (3,11))" || goto fail
%PY% -c "import lark,tomli_w" 2>nul || (
  %PY% -m pip install -r requirements.txt || goto fail
)
%PY% demo.py || goto fail
pause
exit /b 0
:fail
echo Check Python 3.11+ and your internet connection.
pause
exit /b 1
