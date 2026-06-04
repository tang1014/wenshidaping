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
    
    return page_set[0]["DeviceId"], page_set[0].get("Name", "未知设备")

def get_from_cloud():
    try:
        print("\n🔄 尝试从云平台获取数据...")
        
        access_token = get_cloud_access_token()
        print(f"✅ 登录成功！Token获取成功")
        
        device_id, device_name = get_cloud_device_info(access_token)
        print(f"✅ 设备ID: {device_id}, 设备名称: {device_name}")
        
        headers = {"AccessToken": access_token}
        
        data_url = f"{CLOUD_API_URL}/Devices/Datas?devIds={device_id}"
        print(f"📡 数据接口: {data_url}")
        
        data_resp = http_get(data_url, headers)
        print(f"📥 数据响应: {data_resp}")
        
        if not data_resp:
            raise Exception("获取传感器数据失败")
        
        data_result = json.loads(data_resp)
        print(f"📥 传感器数据响应解析: {data_result}")
        
        if data_result.get("StatusCode") != 0 or not data_result.get("ResultObj"):
            raise Exception(f"获取数据失败: {data_result.get('Msg', '未知错误')}")
        
        device_data = data_result["ResultObj"][0]
        print(f"✅ 设备数据: {device_data}")
        
        sensor_values = {}
        datas = device_data.get("Datas", [])
        print(f"📊 原始传感器列表: {datas}")
        
        if not datas:
            print("⚠️ 警告：设备未上报任何传感器数据")
        
        for sensor in datas:
            sensor_values[sensor["ApiTag"]] = sensor["Value"]
            print(f"   - {sensor['ApiTag']}: {sensor['Value']}")
        
        temp_val_raw = sensor_values.get("m_multi_temp", sensor_values.get("temp", sensor_values.get("temperature")))
        temp_val = float(temp_val_raw) if temp_val_raw is not None else 0.0
        humi_val = float(sensor_values.get("m_multi_hum", sensor_values.get("humi", sensor_values.get("humidity", 0))))
        pm25_val = int(float(sensor_values.get("m_multi_pm25", sensor_values.get("pm25", sensor_values.get("pm2_5", 0)))))
        wind_val = float(sensor_values.get("m_wind_speed", sensor_values.get("wind", 0)))
        light_val = int(float(sensor_values.get("m_light", sensor_values.get("light", sensor_values.get("illum", 0)))))
        press_val = int(float(sensor_values.get("m_atmosphericpressu", sensor_values.get("press", sensor_values.get("pressure", 0)))))
        
        press_val = round(press_val / 10, 1)
        
        result = {
            "温度": round(temp_val, 1),
            "湿度": round(humi_val, 1),
            "PM2.5": pm25_val,
            "风速": round(wind_val, 1),
            "光照": light_val,
            "大气压": press_val
        }
        
        print(f"📤 云平台传感器数据: {result}")
        return result
        
    except Exception as e:
        print(f"❌ 云平台获取失败: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("测试云平台传感器数据获取...")
    result = get_from_cloud()
    print(f"\n最终结果: {result}")
