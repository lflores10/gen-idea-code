@echo off
setlocal enabledelayedexpansion

set "ROOT_DIR=%~dp0"

where py >nul 2>nul
if errorlevel 1 (
  echo Python not found. Please install Python 3.
  exit /b 1
)

set "USER_NAME=NoBody"
set /p USER_NAME=User Name (default: NoBody^): 
if "%USER_NAME%"=="" set "USER_NAME=NoBody"

for /f %%i in ('powershell -NoProfile -Command "(Get-Date).AddYears(10).ToString(\"yyyy-MM-dd\")"') do set "DEFAULT_DAY=%%i"
set /p DAY_VALUE=Day YYYY-MM-DD (default: %DEFAULT_DAY%^): 
if "%DAY_VALUE%"=="" set "DAY_VALUE=%DEFAULT_DAY%"

set "OUT_DIR=%ROOT_DIR%output"
set /p OUT_DIR=Output Directory (default: %ROOT_DIR%output^): 
if "%OUT_DIR%"=="" set "OUT_DIR=%ROOT_DIR%output"

set "ZIP_ANSWER=Y"
set /p ZIP_ANSWER=Generate ja-netfilter.zip? [Y/n^]: 

set "NO_ZIP_FLAG="
if /I "%ZIP_ANSWER%"=="N" set "NO_ZIP_FLAG=--no-zip"

set "LICENSE_ID=FV8EM46DQYC5AW9"

py "%ROOT_DIR%cli_app.py" ^
  --user-name "%USER_NAME%" ^
  --day "%DAY_VALUE%" ^
  --license-id "%LICENSE_ID%" ^
  --out "%OUT_DIR%" ^
  %NO_ZIP_FLAG%
