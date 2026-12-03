@echo off
pushd "%~dp0" || (
 echo ERRO: nao foi possivel acessar a pasta do projeto.
 pause
 exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
 echo Execute INSTALAR.bat primeiro.
 pause
 popd
 exit /b 1
)
".venv\Scripts\python.exe" primeiro_clique.py
set "RC=%ERRORLEVEL%"
pause
popd
exit /b %RC%
