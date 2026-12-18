@echo off
cd /d "%~dp0"
set "PY=py"
where py >nul 2>nul || set "PY=python"
%PY% -m pip install -r requirements.txt && %PY% -m src -i examples/garden.conf
pause
