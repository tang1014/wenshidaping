import subprocess
import sys
import os

def run_command(cmd, password=None):
    """运行命令，支持密码输入"""
    try:
        if password:
            # 使用echo提供密码
            full_cmd = f'echo {password} | {cmd}'
        else:
            full_cmd = cmd
        
        result = subprocess.run(
            full_cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)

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
    import base64
    content_b64 = base64.b64encode(content.encode('utf-8')).decode('ascii')
    
    print(f"文件大小: {len(content)} 字节")
    print()
    
    # 创建远程Python脚本
    python_script = '''
import base64
import re

# 读取base64编码的文件内容
content_b64 = """CONTENT_PLACEHOLDER"""

# 解码
content = base64.b64decode(content_b64).decode('utf-8')

# 写入文件
with open('/var/www/greenhouse/server.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("文件更新成功！")
'''
    
    python_script = python_script.replace('CONTENT_PLACEHOLDER', content_b64)
    
    # 创建临时脚本文件
    script_b64 = base64.b64encode(python_script.encode('utf-8')).decode('ascii')
    
    print("正在上传并更新服务器文件...")
    print()
    
    # 执行远程命令
    remote_cmd = f'echo {script_b64} | base64 -d > /tmp/update_script.py && python3 /tmp/update_script.py && rm /tmp/update_script.py'
    ssh_cmd = f'ssh {username}@{server} "{remote_cmd}"'
    
    print("执行命令:", ssh_cmd[:100], "...")
    print()
    
    returncode, stdout, stderr = run_command(ssh_cmd)
    
    if returncode == 0:
        print("✅ 文件更新成功！")
        print(stdout)
    else:
        print("❌ 更新失败")
        print("错误:", stderr)
        return False
    
    print()
    print("正在重启服务...")
    
    # 重启服务
    restart_cmd = f'ssh {username}@{server} "sudo systemctl restart greenhouse"'
    returncode, stdout, stderr = run_command(restart_cmd)
    
    if returncode == 0:
        print("✅ 服务重启成功！")
    else:
        print("⚠️ 服务重启可能需要密码或遇到其他问题")
        print("请手动执行: sudo systemctl restart greenhouse")
    
    print()
    print("=" * 50)
    print("✅ 更新完成！")
    print("请访问 http://8.137.156.103 测试控制功能")
    print("=" * 50)
    
    return True

if __name__ == "__main__":
    main()
    input("\n按Enter键退出...")
