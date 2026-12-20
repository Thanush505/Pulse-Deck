@echo off
setlocal
title Pulse Deck - Update existing installation
set "PD=%LOCALAPPDATA%\Programs\Pulse Deck"
if not exist "%PD%\runtime\python.exe" (
  echo Pulse Deck is missing from the default Windows installation folder.
  pause
  exit /b 1
)
if not exist "%~dp0update.zip" (
  echo Extract all files from the repair ZIP before opening Repair.cmd.
  pause
  exit /b 1
)
echo Save your dashboard, then quit Pulse Deck from the Windows tray.
echo This will update Pulse Deck 2.5.2, 2.6 or 2.6.1 in place and reopen it.
echo Keep the contents of this folder together. Press Ctrl+C to cancel.
pause
cd /d "%PD%"
"%PD%\runtime\python.exe" -B "%~dp0inplace.py"
if errorlevel 1 (
  echo Update failed. Check that Pulse Deck has stopped and try again.
  pause
  exit /b 1
)
echo Updated. Open Check for Updates and look for IN-PLACE UPDATES.
pause
