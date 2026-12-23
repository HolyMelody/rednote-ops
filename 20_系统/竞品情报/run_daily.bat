@echo off
rem RedNote competitor daily pipeline: collect -> compose -> send -> mark
rem Exit codes: 0 ok / 3 no-change (not sent) / 1 failure
setlocal
set "BASE=%~dp0"
set "PY=C:\Users\xyh\AppData\Local\Programs\Python\Python313\python.exe"

"%PY%" "%BASE%collect.py"
if errorlevel 1 goto :fail

"%PY%" "%BASE%compose.py"
set "RC=%ERRORLEVEL%"
if "%RC%"=="3" goto :nosend
if errorlevel 1 goto :fail

powershell -NoProfile -ExecutionPolicy Bypass -File "%BASE%send.ps1"
if errorlevel 1 goto :fail

"%PY%" "%BASE%compose.py" --mark
goto :endok

:nosend
"%PY%" "%BASE%compose.py" --log-nosend
goto :endok

:fail
exit /b 1

:endok
endlocal
exit /b 0
