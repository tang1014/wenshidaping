import subprocess
import sys
import os
import tempfile
import base64

def main():
    print("=" * 50)
    print("温室监控系统 - 服务器更新工具")
    print("=" * 50)
    print()
    
    # 服务器信息
    server = "8.137.156.103"
    username = "root"
    remote_path = "/var/www/greenhouse/server.py"
    local_path = r"D:\TRAE\flask\server.py"
    
    # 读取本地文件
    print(f"读取本地文件: {local_path}")
    with open(local_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 转换为base64
    content_b64 = base64.b64encode(content.encode('utf-8')).decode('ascii')
    
    print(f"文件大小: {len(content)} 字节")
    print()
    
    # 创建远程Python脚本
    python_script = f'''
import base64

# 读取base64编码的文件内容
content_b64 = """{content_b64}"""

# 解码
content = base64.b64decode(content_b64).decode('utf-8')

# 写入文件
with open('/var/www/greenhouse/server.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("文件更新成功！")
'''
    
    # 创建临时脚本文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        script_path = f.name
        f.write(python_script)
    
    print(f"创建临时脚本: {script_path}")
    
    # 将脚本内容也base64编码
    with open(script_path, 'rb') as f:
        script_b64 = base64.b64encode(f.read()).decode('ascii')
    
    print("正在上传并更新服务器文件...")
    print()
    
    # 分块上传脚本
    # 使用SSH和管道，避免命令行参数过长
    upload_cmd = f'echo {script_b64} | base64 -d > /tmp/update_script.py'
    
    print("第一步: 上传脚本...")
    ssh_upload = subprocess.Popen(
        f'ssh {username}@{server} "{upload_cmd}"',
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    stdout, stderr = ssh_upload.communicate(timeout=30)
    
    if ssh_upload.returncode == 0:
        print("✅ 脚本上传成功")
    else:
        print("❌ 脚本上传失败")
        print(stderr.decode())
        os.unlink(script_path)
        return False
    
    print()
    print("第二步: 执行更新脚本...")
    
    # 执行更新脚本
    ssh_exec = subprocess.Popen(
        f'ssh {username}@{server} "python3 /tmp/update_script.py && rm /tmp/update_script.py"',
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    stdout, stderr = ssh_exec.communicate(timeout=60)
    
    print(stdout)
    
    if ssh_exec.returncode == 0:
        print()
        print("正在重启服务...")
        
        # 重启服务
        ssh_restart = subprocess.Popen(
            f'ssh {username}@{server} "sudo systemctl restart greenhouse"',
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = ssh_restart.communicate(timeout=30)
        
        if ssh_restart.returncode == 0:
            print("✅ 服务重启成功！")
        else:
            print("⚠️ 服务重启可能需要密码")
        
        print()
        print("=" * 50)
        print("✅ 更新完成！")
        print("请访问 http://8.137.156.103 测试控制功能")
        print("=" * 50)
        
    else:
        print("❌ 更新脚本执行失败")
        print(stderr)
    
    # 清理临时文件
    os.unlink(script_path)
    
    return True

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
