
import paramiko
import os

def upload_project():
    hostname = '8.137.156.103'
    port = 22
    username = 'root'
    local_base = r'D:\TRAE\flask'
    remote_base = '/var/www/greenhouse'

    files_to_upload = [
        ('server.py', 'server.py'),
        ('templates/index.html', 'templates/index.html'),
        ('static/jsmpeg.min.js', 'static/jsmpeg.min.js'),
        ('static/shuju.png', 'static/shuju.png'),
    ]

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        print(f"正在连接到 {hostname}...")
        # 这里需要你有SSH密钥或者输入密码
        # 如果用密码的话，需要 password='你的密码'
        # 如果用密钥的话，需要 key_filename='你的密钥路径'
        ssh.connect(hostname, port=port, username=username)
        
        sftp = ssh.open_sftp()

        for local_file, remote_file in files_to_upload:
            local_path = os.path.join(local_base, local_file)
            remote_path = os.path.join(remote_base, remote_file)

            print(f"正在上传 {local_file} -> {remote_file}...")
            try:
                sftp.put(local_path, remote_path)
                print(f"✅ {local_file} 上传成功！")
            except Exception as e:
                print(f"❌ {local_file} 上传失败: {e}")

        sftp.close()
        ssh.close()

        print("\n🎉 所有文件上传完成！")
        print("现在请登录服务器重启服务：")
        print("  ssh root@8.137.156.103")
        print("  systemctl restart greenhouse")
        return True

    except Exception as e:
        print(f"❌ 上传失败: {e}")
        print("\n💡 提示：")
        print("如果需要密码，请修改代码在 connect() 里添加 password='你的密码'")
        print("或者直接用 WinSCP 手动上传以下文件：")
        for local_file, _ in files_to_upload:
            print(f"  - {local_file}")
        return False

if __name__ == "__main__":
    upload_project()
    input("\n按Enter键退出...")

