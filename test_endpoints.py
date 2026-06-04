import urllib.request
import urllib.error
import json

CLOUD_API_URL = "https://api.nlecloud.com"
CLOUD_ACCOUNT = "17309478628"
CLOUD_PASSWORD = "17309478628"

def http_post(url, headers, data):
    try:
        data = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.read().decode('utf-8'), resp.status
    except urllib.error.HTTPError as e:
        return None, e.code
    except Exception as e:
        return None, str(e)

def http_get(url, headers=None, timeout=8):
    try:
        req = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8'), resp.status
    except Exception as e:
        return None, str(e)

print("测试云平台命令接口...")

# 登录
login_url = f"{CLOUD_API_URL}/Users/Login"
login_data = {"Account": CLOUD_ACCOUNT, "Password": CLOUD_PASSWORD, "IsRememberMe": True}
login_resp, status = http_post(login_url, {"Content-Type": "application/json"}, login_data)

if login_resp:
    login_result = json.loads(login_resp)
    if login_result.get("StatusCode") == 0 and login_result.get("ResultObj"):
        token = login_result["ResultObj"]["AccessToken"]
        print(f"✅ 登录成功！Token: {token[:20]}...")
        
        headers = {"AccessToken": token, "Content-Type": "application/json"}
        
        # 测试不同的命令接口
        endpoints = [
            '/Cmds',
            '/DeviceCmds', 
            '/Device/Cmd',
            '/Device/Command',
            '/Cmd',
            '/api/DeviceCmds',
            '/api/Cmds',
            '/v1/DeviceCmds',
            '/v2/DeviceCmds',
            '/Devices/Cmd',
            '/Services/DeviceCmds',
            '/Control/DeviceCmds'
        ]
        
        test_data = {"DeviceID": 1306440, "ApiTag": "m_fan", "Value": "0"}
        
        print("\n测试各种命令接口:")
        for endpoint in endpoints:
            url = f"{CLOUD_API_URL}{endpoint}"
            resp, status = http_post(url, headers, test_data)
            print(f"{endpoint}: 状态码={status}, 响应={resp[:50] if resp else '无'}")
            
    else:
        print(f"❌ 登录失败: {login_result.get('Msg', '未知错误')}")
else:
    print(f"❌ 登录请求失败: {status}")
