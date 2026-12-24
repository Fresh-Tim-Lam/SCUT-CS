@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
set PORT=8765

where python >nul 2>nul
if errorlevel 1 (
  echo 未找到 python，请先安装 Python 3 并加入 PATH。
  pause
  exit /b 1
)

netstat -ano | findstr /R /C:":%PORT% .*LISTENING" >nul 2>nul
if errorlevel 1 (
  echo 正在启动本地服务 http://127.0.0.1:%PORT% ...
  start "galaxy-http" /min python -m http.server %PORT% --bind 127.0.0.1 --directory "%~dp0"
  timeout /t 1 /nobreak >nul
)
start "" "http://127.0.0.1:%PORT%/galaxy/manage.html"
endlocal
