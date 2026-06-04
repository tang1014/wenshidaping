# 创建批处理文件，用户可以手动运行
@echo off
chcp 65001 > nul
echo ========================================
echo 温室监控系统 - 服务器更新工具
echo ========================================
echo.
echo 请确保已配置SSH密钥或准备好密码
echo.

set SERVER=8.137.156.103
set USER=root
set REMOTE_PATH=/var/www/greenhouse/server.py
set LOCAL_PATH=D:\TRAE\flask\server.py

echo 正在上传文件...
echo.

# 方法1: 使用SCP
scp -o StrictHostKeyChecking=no "%LOCAL_PATH%" %USER%@%SERVER%:%REMOTE_PATH%

if %ERRORLEVEL% EQU 0 (
    echo.
    echo 文件上传成功！
    echo.
    echo 正在重启服务...
    echo.
    
    ssh -o StrictHostKeyChecking=no %USER%@%SERVER% "sudo systemctl restart greenhouse"
    
    if %ERRORLEVEL% EQU 0 (
        echo.
        echo ========================================
        echo ✅ 更新完成！
        echo 请访问 http://%SERVER% 测试控制功能
        echo ========================================
    ) else (
        echo.
        echo ⚠️ 服务重启可能需要手动执行
        echo 请运行: sudo systemctl restart greenhouse
    )
) else (
    echo.
    echo ❌ 文件上传失败
    echo 请检查SSH连接和密码
)

echo.
pause
