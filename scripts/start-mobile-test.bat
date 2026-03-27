@echo off
chcp 65001 >nul
title 桐庐旅游百事通 - 手机测试

echo ==========================================
echo   桐庐旅游百事通 - 手机测试启动
echo ==========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python
    pause
    exit /b 1
)

echo ✅ Python 已安装

:: 启动服务
echo.
echo 🚀 启动后端服务...
start /B python src/main.py -m http -p 5000

:: 等待服务启动
timeout /t 5 /nobreak >nul

:: 检查服务
curl -s http://localhost:5000/health | findstr "ok" >nul
if errorlevel 1 (
    echo ❌ 后端服务启动失败
    pause
    exit /b 1
)

echo ✅ 后端服务启动成功

echo.
echo ==========================================
echo   🎉 服务启动成功！
echo ==========================================
echo.
echo 📱 手机测试步骤：
echo.
echo 1. 启动内网穿透（新开终端）：
echo    ngrok http 5000
echo.
echo 2. 获取公网地址：
echo    复制 ngrok 显示的 https://xxx.ngrok-free.app
echo.
echo 3. 在手机浏览器打开：
echo    https://你的地址/assets/test-h5.html
echo    https://你的地址/assets/test-panel.html
echo.
echo 4. 测试完成后关闭此窗口停止服务
echo.
echo ==========================================
echo.
echo 按任意键停止服务...
pause >nul

:: 停止服务
taskkill /F /IM python.exe >nul 2>&1
echo 服务已停止
