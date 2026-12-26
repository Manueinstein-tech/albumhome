@echo off
cd /d "%~dp0"
if not exist .venv (
  echo Preparando AlbumHome por primera vez. Necesita internet...
  py -3 -m venv .venv || goto nopython
  .venv\Scripts\python -m pip install -q -r requirements.txt || goto failed
)
echo AlbumHome esta abierto. Deja esta ventana abierta mientras lo usas.
.venv\Scripts\python app.py
exit /b
:nopython
echo Falta Python 3.11 o superior: https://www.python.org/downloads/
pause
exit /b 1
:failed
rmdir /s /q .venv
echo No se pudo preparar. Revisa tu internet y abre este archivo otra vez.
pause
