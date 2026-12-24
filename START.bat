@echo off
cd /d "%~dp0"
py -3.12 -V >nul 2>&1
if errorlevel 1 (python launch.py) else (py -3.12 launch.py)
if errorlevel 1 pause
