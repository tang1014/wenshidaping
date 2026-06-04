import urllib.request
import urllib.error
import json

CLOUD_API_URL = "https://api.nlecloud.com"
CLOUD_ACCOUNT = "17309478628"
CLOUD_PASSWORD = "17309478628"
DEVICE_TAG = "E93f34e6c42"

def http_post(url, headers, data):
    try:
        data = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=12) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        print(f"POST请求失败 [{url}]: {e}")
        return None

def http_get(url, headers=None, timeout=8):
    try:
        req = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        print(f"GET请求失败 [{url}]: {e}")
        return None

def get_cloud_access_token():
    login_url = f"{CLOUD_API_URL}/Users/Login"
    login_data = {"Account": CLOUD_ACCOUNT, "Password": CLOUD_PASSWORD, "IsRememberMe": True}
    
    login_resp = http_post(login_url, {"Content-Type": "application/json"}, login_data)
    if not login_resp:
        raise Exception("登录请求失败")
    
    login_result = json.loads(login_resp)
    
    if login_result.get("StatusCode") != 0 or not login_result.get("ResultObj"):
        raise Exception(f"登录失败: {login_result.get('Msg', '未知错误')}")
    
    return login_result["ResultObj"]["AccessToken"]

def get_cloud_device_info(access_token):
    device_url = f"{CLOUD_API_URL}/Devices?Tag={DEVICE_TAG}"
    headers = {"AccessToken": access_token}
    
    device_resp = http_get(device_url, headers)
    if not device_resp:
        raise Exception("获取设备信息失败")
    
    device_result = json.loads(device_resp)
    
    if device_result.get("StatusCode") != 0 or not device_result.get("ResultObj"):
        raise Exception(f"获取设备失败: {device_result.get('Msg', '未知错误')}")
    
    page_set = device_result["ResultObj"].get("PageSet", [])
    if not page_set:
        raise Exception("未找到设备")
    
    return page_set[0]["DeviceID"], page_set[0].get("Name", "未知设备")

def test_control():
    try:
        print("测试最终修复后的执行器控制功能...")
        
        access_token = get_cloud_access_token()
        print(f"✅ 登录成功！Token获取成功")
        
        device_id, device_name = get_cloud_device_info(access_token)
        print(f"✅ 设备ID: {device_id}, 设备名称: {device_name}")
        
        # 使用正确的命令接口
        command_url = f"{CLOUD_API_URL}/Devices/Cmd"
        headers = {
            "AccessToken": access_token,
            "Content-Type": "application/json"
        }
        
        # 使用完整的命令数据
        test_command = {
            "DeviceID": device_id,
            "Name": device_name,
            "Tag": DEVICE_TAG,
            "ApiTag": "m_strobe_yellow",
            "Value": "1"
        }
        
        print(f"\n📡 测试命令接口: {command_url}")
        print(f"📡 测试命令: {test_command}")
        
        command_resp = http_post(command_url, headers, test_command)
        print(f"📥 命令响应: {command_resp}")
        
        if command_resp:
            try:
                command_result = json.loads(command_resp)
                print(f"📥 命令响应解析: {command_result}")
                
                if command_result.get("StatusCode") == 0:
                    print("✅ 命令发送成功！")
                else:
                    print(f"❌ 命令执行失败: {command_result.get('Msg', '未知错误')}")
            except Exception as e:
                print(f"❌ 解析响应失败: {e}")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_control()
