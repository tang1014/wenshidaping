$serverPath = "/var/www/greenhouse/server.py"
$localPath = "D:\TRAE\flask\server.py"

Add-Type -AssemblyName System.Net.Http
Add-Type -Path "C:\Windows\Microsoft.NET\assembly\GAC_MSIL\System.Net.Http\v4.0_4.0.0.0__b03f5f7f11d50a3a\System.Net.Http.dll"

$username = "root"
$password = ""

Write-Host "请输入服务器密码（或按Enter使用SSH密钥）:"
$password = Read-Host -AsSecureString
$password = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($password))

$command = @"
set timeout 30
spawn scp -o StrictHostKeyChecking=no '$localPath' ${username}@8.137.156.103:$serverPath
expect {
    "password:" {
        send "$password`r"
        expect eof
    }
    "yes/no?" {
        send "yes`r"
        expect "password:"
        send "$password`r"
        expect eof
    }
    eof {
        catch wait result
        exit [lindex `$result 3]
    }
}
"@

Write-Host "正在上传文件..."
$scriptPath = "$env:TEMP\upload_script.ps1"
$command | Out-File -FilePath $scriptPath -Encoding UTF8

try {
    $process = Start-Process powershell -ArgumentList "-ExecutionPolicy Bypass -File `"$scriptPath`"" -Wait -PassThru -WindowStyle Hidden
    if ($process.ExitCode -eq 0) {
        Write-Host "文件上传成功"
    } else {
        Write-Host "文件上传失败，退出码: $($process.ExitCode)"
    }
} catch {
    Write-Host "上传出错: $_"
} finally {
    Remove-Item $scriptPath -ErrorAction SilentlyContinue
}
