import paramiko
import os

def upload_file():
    hostname = '8.137.156.103'
    port = 22
    username = 'root'
    local_path = r'D:\TRAE\flask\server.py'
    remote_path = '/var/www/greenhouse/server.py'

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print(f"正在连接到 {hostname}...")
        ssh.connect(hostname, port=port, username=username)

        sftp = ssh.open_sftp()
        print(f"正在上传文件到 {remote_path}...")
        sftp.put(local_path, remote_path)
        sftp.close()
        ssh.close()

        print("✅ 文件上传成功！")
        return True

    except Exception as e:
        print(f"❌ 上传失败: {e}")
        return False

if __name__ == "__main__":
    upload_file()
    input("按Enter键退出...")
