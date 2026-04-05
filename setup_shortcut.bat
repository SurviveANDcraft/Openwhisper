@echo off
echo Creating shortcut and adding to startup...
powershell -ExecutionPolicy Bypass -File "%~dp0setup_shortcut.ps1"
pause
