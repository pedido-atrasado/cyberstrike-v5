@echo off
setlocal

set "ROOT=%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo Python nao encontrado no PATH.
  pause
  exit /b 1
)

if "%~1"=="" (
  echo Cyberstrike pronto.
  echo Digite uma instrucao e pressione Enter.
  echo Para sair, deixe em branco e pressione Enter.
  :prompt
  set "CYBER_INPUT="
  set /p CYBER_INPUT=cyber^> 
  if "%CYBER_INPUT%"=="" exit /b 0
  python "%ROOT%cyberstrike.py" -- "%CYBER_INPUT%"
  echo.
  goto prompt
)

python "%ROOT%cyberstrike.py" %*
if errorlevel 1 pause
exit /b %ERRORLEVEL%
