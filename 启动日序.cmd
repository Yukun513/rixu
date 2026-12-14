@echo off
setlocal
cd /d "%~dp0"
title Rixu
py -3 -c "import sqlite3,sys; assert sys.version_info >= (3,9)" >nul 2>&1
if not errorlevel 1 (
  py -3 app.py
  goto done
)
set "RIXU_PY="
for /f "usebackq delims=" %%P in (`powershell.exe -NoProfile -Command "Get-AppxPackage '*CodexPrimaryRuntime*' -ErrorAction SilentlyContinue | ForEach-Object { Join-Path $_.InstallLocation 'dependencies\python\python.exe' }"`) do if exist "%%P" set "RIXU_PY=%%P"
if defined RIXU_PY (
  "%RIXU_PY%" app.py
  goto done
)
python app.py
:done
if errorlevel 1 (
  echo Please check that Python 3.9 or newer is available.
  pause
)

