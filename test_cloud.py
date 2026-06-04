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

print("测试云平台连接...")

login_url = f"{CLOUD_API_URL}/Users/Login"
login_data = {"Account": CLOUD_ACCOUNT, "Password": CLOUD_PASSWORD, "IsRememberMe": True}
print(f"登录地址: {login_url}")
print(f"登录数据: {login_data}")

login_resp = http_post(login_url, {"Content-Type": "application/json"}, login_data)
print(f"登录响应: {login_resp}")

if login_resp:
    try:
        login_result = json.loads(login_resp)
        print(f"解析结果: {login_result}")
        if login_result.get("StatusCode") == 0 and login_result.get("ResultObj"):
            access_token = login_result["ResultObj"]["AccessToken"]
            print(f"✅ 登录成功！Token: {access_token[:20]}...")
            
            device_url = f"{CLOUD_API_URL}/Devices?Tag={DEVICE_TAG}"
            device_resp = http_get(device_url, {"AccessToken": access_token})
            print(f"设备响应: {device_resp}")
            
            if device_resp:
                device_result = json.loads(device_resp)
                print(f"设备解析结果: {device_result}")
        else:
            print(f"❌ 登录失败: {login_result.get('Msg', '未知错误')}")
    except Exception as e:
        print(f"解析登录响应失败: {e}")
