@echo off
echo ========================================
echo   温室监控系统 - 摄像头服务启动
echo ========================================
echo.

echo [1/2] 启动流媒体服务器...
start "流媒体服务器" cmd /k "cd /d %~dp0 && node stream_server.js"

timeout /t 2 /nobreak >nul

echo [2/2] 启动 Flask 应用...
start "Flask应用" cmd /k "cd /d %~dp0 && python server.py"

echo.
echo ========================================
echo   启动完成！
echo.
echo   请访问以下地址：
echo   主页面:   http://localhost:5000
echo   摄像头:   http://localhost:5000/camera
echo ========================================
echo.
pause
