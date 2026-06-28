@echo off
chcp 65001 >nul
title Bambu AI Slicer Helper

echo ========================================
echo   Bambu AI Slicer Helper - 一键启动
echo ========================================
echo.

REM 检查 Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.10+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 检查虚拟环境或安装依赖
if not exist ".venv" (
    echo [1/3] 正在创建虚拟环境...
    python -m venv .venv
)

echo [2/3] 正在安装依赖...
call .venv\Scripts\pip install -r requirements.txt -q

echo [3/3] 正在启动服务...
start "" http://127.0.0.1:9000
call .venv\Scripts\python -m uvicorn web.app:app --host 127.0.0.1 --port 9000

pause