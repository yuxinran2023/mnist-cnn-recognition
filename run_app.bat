@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"
title MNIST CNN 手写数字识别系统

where python >nul 2>nul
if errorlevel 1 (
  echo [错误] 未检测到 Python，请安装 Python 3.10-3.12 并勾选 Add to PATH
  pause & exit /b 1
)

echo [1/4] 安装依赖...
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 python -m pip install -r requirements.txt

echo [2/4] 下载 MNIST（已存在则跳过）...
if not exist data\mnist.npz python data\download_data.py

echo [3/4] 训练模型（已存在则跳过）...
if not exist artifacts\mnist_cnn.pth python src\train.py --epochs 3

echo [4/4] 启动服务 http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000
python -m uvicorn app.app:app --host 127.0.0.1 --port 8000
pause
