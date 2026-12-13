@echo off
setlocal
cd /d "%~dp0"
if not exist env\Scripts\python.exe py -3 -m venv env
if not exist env\Scripts\python.exe goto fail
if not exist env\pulse08.ready (
 env\Scripts\python.exe -m pip install -r requirements.txt
 if errorlevel 1 goto fail
 echo ready>env\pulse08.ready
)
env\Scripts\python.exe deck.py %*
if errorlevel 1 pause
exit /b
:fail
echo Setup failed. Check internet access and Python 3.12 with the py launcher.
pause
