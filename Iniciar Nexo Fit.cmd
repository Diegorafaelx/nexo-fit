@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PY=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist ".venv\Scripts\python.exe" goto ambiente
if not exist "%PY%" goto criar
if not exist "..\.portal-runtime\flask\__init__.py" goto criar
set "PYTHONPATH=%CD%\..\.portal-runtime"
goto iniciar
:criar
python -m venv .venv
if errorlevel 1 goto falha
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto falha
:ambiente
set "PY=%CD%\.venv\Scripts\python.exe"
:iniciar
"%PY%" iniciar.py
if not errorlevel 1 exit /b
:falha
echo Verifique o Python e as dependencias conforme README.md.
pause
