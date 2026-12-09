@echo off
cd /d "%~dp0"
where py >nul 2>&1
if %errorlevel% equ 0 (
  py -3 -B studio\server.py
) else (
  python -B studio\server.py
)
pause
