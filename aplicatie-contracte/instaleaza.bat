@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Instalez ce are nevoie aplicatia...
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo A aparut o eroare. Verifica daca Python este instalat ^(vezi README^).
) else (
  echo.
  echo Gata! Acum porneste aplicatia cu dublu-clic pe porneste.bat
)
pause
