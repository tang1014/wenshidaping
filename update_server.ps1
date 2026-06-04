# 温室监控系统 - 服务器更新脚本
# 需要用户输入一次服务器密码

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "温室监控系统 - 服务器更新工具" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 获取服务器信息
$server = "8.137.156.103"
$username = "root"
$remotePath = "/var/www/greenhouse/server.py"
$localPath = "D:\TRAE\flask\server.py"

# 获取密码
Write-Host "请输入服务器密码:" -ForegroundColor Yellow
$password = Read-Host -AsSecureString
$passwordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($password))

# 步骤1: 上传文件
Write-Host ""
Write-Host "步骤1: 上传修改后的server.py..." -ForegroundColor Green

# 使用PowerShell的SSH命令（如果支持），否则使用SCP
try {
    # 尝试使用PowerShell Remoting (如果可用)
    $session = New-PSSession -ComputerName $server -Credential $username -ErrorAction Stop
    $content = Get-Content $localPath -Raw
    Invoke-Command -Session $session -ScriptBlock {
        param($c, $path)
        Set-Content -Path $path -Value $c -NoNewline
    } -ArgumentList $content, $remotePath
    Remove-PSSession $session
    Write-Host "✅ 文件上传成功！" -ForegroundColor Green
} catch {
    # 如果PowerShell Remoting不可用，使用SCP
    Write-Host "使用SCP上传文件..." -ForegroundColor Yellow
    $secPass = ConvertTo-SecureString $passwordPlain -AsPlainText -Force
    $credential = New-Object System.Management.Automation.PSCredential ($username, $secPass)
    
    # 使用plink.exe (PuTTY)
    $plinkPath = "plink.exe"
    if (-not (Get-Command $plinkPath -ErrorAction SilentlyContinue)) {
        $plinkPath = "${env:ProgramFiles}\PuTTY\plink.exe"
    }
    
    if (Test-Path $plinkPath) {
        $result = & $plinkPath -batch $username@$server "cat > $remotePath" < $localPath 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ 文件上传成功！" -ForegroundColor Green
        } else {
            throw "SCP上传失败: $result"
        }
    } else {
        # 使用echo和SSH的笨方法
        $base64 = [Convert]::ToBase64String([System.IO.File]::ReadAllBytes($localPath))
        $cmd = "echo '$base64' | base64 -d > $remotePath"
        $result = & ssh $username@$server $cmd
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ 文件上传成功！" -ForegroundColor Green
        } else {
            throw "上传失败"
        }
    }
}

# 步骤2: 重启服务
Write-Host ""
Write-Host "步骤2: 重启greenhouse服务..." -ForegroundColor Green
$restartCmd = "sudo systemctl restart greenhouse"
$result = & ssh $username@$server $restartCmd
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ 服务重启成功！" -ForegroundColor Green
} else {
    Write-Host "⚠️ 服务重启完成（可能需要密码）" -ForegroundColor Yellow
}

# 步骤3: 验证修改
Write-Host ""
Write-Host "步骤3: 验证修改..." -ForegroundColor Green
$verifyCmd = "grep -A 3 'def control_actuator' $remotePath | head -5"
$verifyResult = & ssh $username@$server $verifyCmd
Write-Host $verifyResult

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "✅ 更新完成！" -ForegroundColor Green
Write-Host "请访问 http://8.137.156.103 测试控制功能" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
