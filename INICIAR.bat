@echo off
setlocal
pushd "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" (
 set "PY=.venv\Scripts\python.exe"
) else (
 set "PY=python"
)
"%PY%" -c "import pypdf" >nul 2>&1
if errorlevel 1 (
 echo Biblioteca pypdf ausente. Execute INSTALAR.bat nesta pasta antes de iniciar.
 pause
 popd
 exit /b 1
)
"%PY%" app.py
set "RC=%ERRORLEVEL%"
pause
popd
exit /b %RC%
