@echo off
title 股票起落点检测系统
echo ==========================================
echo    股票起落点检测系统 v0.1
echo ==========================================
echo.
echo 正在启动服务...
echo.

cd /d "%~dp0backend"
start /b python -m uvicorn main:app --host 127.0.0.1 --port 8000 >nul 2>&1

echo 等待服务就绪...
timeout /t 2 /nobreak >nul

echo 打开浏览器...
start http://127.0.0.1:8000

echo.
echo 系统已启动！浏览器将自动打开。
echo 按任意键关闭服务...
pause >nul
taskkill /f /im python.exe /fi "WINDOWTITLE eq *uvicorn*" >nul 2>&1
