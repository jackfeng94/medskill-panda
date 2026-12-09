@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"
rem Read and write files as UTF-8 whatever the Windows code page is.
set PYTHONUTF8=1
rem Claude Code and Codex installers put their programs here; add them for this window
rem even if the user PATH was never updated.
set "PATH=%USERPROFILE%\.local\bin;%APPDATA%\npm;%PATH%"

call :findpython
if not defined PANDA_PY (
  echo.
  echo  Python 3 was not found on this computer.
  echo  Khong tim thay Python 3 tren may.
  echo.
  where winget >nul 2>&1
  if !errorlevel! equ 0 (
    choice /C YN /M " Install Python 3.12 now with winget? / Cai Python 3.12 ngay bay gio?"
    if !errorlevel! equ 1 (
      winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
      call :findpython
    )
  )
)
if not defined PANDA_PY (
  echo.
  echo  Install Python 3 from https://www.python.org/downloads/windows/
  echo  and tick "Add python.exe to PATH". Then open this file again.
  echo  Cai Python 3 tu dia chi tren, danh dau "Add python.exe to PATH", roi mo lai file nay.
  echo.
  pause
  exit /b 1
)
call :checkgit
echo Starting Medskill Panda Studio with !PANDA_PY! ...
!PANDA_PY! -B studio\server.py
pause
exit /b 0

:findpython
rem Try the py launcher, then python on PATH, then the usual per-user install folders.
rem Each candidate must really run Python 3.9+ (the Microsoft Store stub does not).
set PANDA_PY=
for %%C in ("py -3" "python" "python3") do (
  if not defined PANDA_PY (
    %%~C -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && set "PANDA_PY=%%~C"
  )
)
if not defined PANDA_PY (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do (
    if not defined PANDA_PY if exist "%%~D\python.exe" (
      "%%~D\python.exe" -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && set "PANDA_PY="%%~D\python.exe""
    )
  )
)
exit /b 0

:checkgit
rem Claude Code runs its Bash tool, and the plugin hooks, through Git Bash when it is installed.
rem Without it Claude falls back to PowerShell, which many skill scripts were not written for.
if exist "%ProgramFiles%\Git\bin\bash.exe" exit /b 0
if exist "%LOCALAPPDATA%\Programs\Git\bin\bash.exe" exit /b 0
if defined CLAUDE_CODE_GIT_BASH_PATH exit /b 0
echo.
echo  Git for Windows (Git Bash) is not installed. Claude Code works better with it.
echo  Chua cai Git for Windows (Git Bash). Claude Code chay on dinh hon khi co no.
where winget >nul 2>&1
if errorlevel 1 (
  echo  Download: https://git-scm.com/downloads/win
  exit /b 0
)
choice /C YN /M " Install Git for Windows now with winget? / Cai Git ngay bay gio?"
if errorlevel 2 exit /b 0
winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements
exit /b 0
