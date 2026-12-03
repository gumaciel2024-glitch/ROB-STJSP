@echo off
setlocal
pushd "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" (
 ".venv\Scripts\python.exe" painel_calibracao.py
) else (
 python painel_calibracao.py
)
set "RC=%ERRORLEVEL%"
pause
popd
exit /b %RC%
