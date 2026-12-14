@echo off
setlocal
pushd "%~dp0" || (
 echo ERRO: nao foi possivel acessar a pasta do projeto.
 pause
 exit /b 1
)
title ROB-STJSP - Instalador
echo Verificando Python...
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
    set "PY=py -3.12"
    goto setup
)
python -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if not errorlevel 1 (
    set "PY=python"
    goto setup
)
echo Python nao encontrado. Tentando instalar Python 3.12...
where winget >nul 2>&1
if errorlevel 1 goto missing
winget install --id Python.Python.3.12 -e --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto missing
echo Feche esta janela e execute novamente este arquivo para atualizar o PATH.
pause
popd
exit /b 0
:setup
if not exist requirements.txt (
    echo ERRO: requirements.txt nao encontrado. Extraia o ZIP completo.
    goto failed
)
if not exist ".venv\Scripts\python.exe" (
    %PY% -m venv .venv
    if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt opencv-python pillow numpy
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -c "import openpyxl, pyautogui, cv2, PIL, numpy, tkinter, pyperclip, pywinauto, pypdf; print('Bibliotecas verificadas.')"
if errorlevel 1 goto failed
echo Instalacao concluida com sucesso.
echo Para executar: .venv\Scripts\python.exe app.py
pause
popd
exit /b 0
:missing
echo Instale Python 3.12 em https://www.python.org/downloads/windows/
echo Marque Add Python to PATH. Depois reabra este instalador.
:failed
echo Instalacao nao concluida. Confira as mensagens acima.
pause
popd
exit /b 1
