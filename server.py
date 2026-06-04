from flask import Flask, jsonify, render_template, request, session, redirect, url_for
from flask_cors import CORS
import urllib.request
import urllib.error
import json
import socket
import time

app = Flask(__name__)
app.secret_key = 'greenhouse-monitor-secret-key-2024'
CORS(app)

# 登录配置
LOGIN_PASSWORD = "200514"
MAX_ATTEMPTS = 5

# 云平台配置
CLOUD_API_URL = "https://api.nlecloud.com"
CLOUD_ACCOUNT = "17309478628"
CLOUD_PASSWORD = "17309478628"
DEVICE_TAG = "E93f34e6c42"
DEEPSEEK_KEY = "sk-6c056cfa4d2f4b9ca90d6c3c361d2086"

# 本地网关配置（备用）
GATEWAY_URL = "http://172.18.6.16"
GATEWAY_PORT = 80
MODBUS_GATEWAY_IP = "172.18.6.18"
MODBUS_GATEWAY_PORT = 502

# 执行器配置（根据云平台截图更新）
ACTUATORS = {
    "m_fan": {"name": "风扇", "slave": 1, "addr": 1, "type": "coil"},
    "m_lamp": {"name": "路灯", "slave": 1, "addr": 2, "type": "coil"},
    "m_strobe_yellow": {"name": "报警黄灯", "slave": 1, "addr": 3, "type": "coil"},
    "m_pushrod_putt": {"name": "打开温室大门", "slave": 1, "addr": 4, "type": "coil"},
    "m_pushrod_back": {"name": "关闭温室大门", "slave": 1, "addr": 5, "type": "coil"}
}

def http_get(url, headers=None, timeout=8):
    try:
        req = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        print(f"GET请求失败 [{url}]: {e}")
        return None

def http_post(url, headers, data, timeout=12):
    try:
        data = json.dumps(data).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        print(f"POST请求失败 [{url}]: {e}")
        return None

def http_post_raw(url, headers, data, timeout=12):
    """发送原始数据的POST请求（不JSON序列化）"""
    try:
        data_bytes = str(data).encode('utf-8')
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method='POST')
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode('utf-8')
    except Exception as e:
        print(f"POST Raw请求失败 [{url}]: {e}")
        return None

def get_from_gateway():
    """从本地网关获取数据"""
    try:
        print("\n🔄 尝试从本地网关获取数据...")
        gateway_full_url = f"{GATEWAY_URL}:{GATEWAY_PORT}/api/sensors"
        print(f"📡 网关地址: {gateway_full_url}")
        
        resp = http_get(gateway_full_url, timeout=5)
        if not resp:
            raise Exception("网关无响应")
        
        data = json.loads(resp)
        print(f"📥 网关响应: {data}")
        
        return {
            "温度": round(float(data.get('temp', data.get('temperature', 0))), 1),
            "湿度": round(float(data.get('humi', data.get('humidity', 0))), 1),
            "PM2.5": int(data.get('pm25', data.get('pm2_5', 0))),
            "风速": round(float(data.get('wind', data.get('wind_speed', 0))), 1),
            "光照": int(data.get('light', data.get('illum', 0))),
            "大气压": int(data.get('press', data.get('pressure', 0)))
        }
    except Exception as e:
        print(f"❌ 网关获取失败: {e}")
        return None

def get_cloud_access_token():
    """获取云平台访问令牌"""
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
    """获取云平台设备信息"""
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

def control_actuator_modbus(api_tag, value):
    """通过 Modbus TCP 直接控制执行器"""
    try:
        print(f"\n🎮 通过 Modbus TCP 控制执行器: {api_tag} = {value}")
        
        if api_tag not in ACTUATORS:
            raise Exception(f"未知的执行器标识: {api_tag}")
        
        actuator = ACTUATORS[api_tag]
        print(f"📡 执行器配置: {actuator}")
        
        actuator_type = actuator.get("type", "coil")
        
        if actuator_type == "text":
            print(f"⚠️ LCD 文本显示暂不支持直接 Modbus 控制")
            return None
        
        try:
            import socket
            from struct import pack, unpack
            
            slave_id = actuator.get("slave", 1)
            register_addr = actuator.get("addr", 0)
            
            if actuator_type == "register":
                register_value = int(value)
                min_val = actuator.get("min", 0)
                max_val = actuator.get("max", 65535)
                
                if register_value < min_val or register_value > max_val:
                    raise Exception(f"数值超出范围 [{min_val}-{max_val}]")
                
                print(f"📡 Modbus 配置: Slave={slave_id}, RegAddr={register_addr}, Value={register_value} (保持寄存器)")
                function_code = 6
                
                transaction_id = 1
                protocol_id = 0
                length = 6
                unit_id = slave_id
                address = register_addr
                
                request = pack('>HHHBBHH', 
                              transaction_id, 
                              protocol_id, 
                              length, 
                              unit_id, 
                              function_code, 
                              address,
                              register_value)
                
                print(f"📡 Modbus 请求 (功能码06): {request.hex()}")
                
            else:
                coil_value = 1 if str(value) in ["1", "on", "true"] else 0
                
                print(f"📡 Modbus 配置: Slave={slave_id}, CoilAddr={register_addr}, Value={coil_value} (线圈)")
                function_code = 5
                
                transaction_id = 1
                protocol_id = 0
                length = 6
                unit_id = slave_id
                address = register_addr
                value_bytes = b'\xff\x00' if coil_value else b'\x00\x00'
                
                request = pack('>HHHBBH', 
                              transaction_id, 
                              protocol_id, 
                              length, 
                              unit_id, 
                              function_code, 
                              address)
                request += value_bytes
                
                print(f"📡 Modbus 请求 (功能码05): {request.hex()}")
            
            print(f"   - 事务ID: {transaction_id:04X}")
            print(f"   - 协议ID: {protocol_id:04X}")
            print(f"   - 长度: {length:04X}")
            print(f"   - 单元ID: {unit_id:02X}")
            print(f"   - 功能码: {function_code:02X}")
            print(f"   - 起始地址: {address:04X}")
            if actuator_type == "register":
                print(f"   - 寄存器值: {register_value:04X}")
            else:
                print(f"   - 线圈值: {value_bytes.hex()}")
            
            print(f"🔌 连接到 {MODBUS_GATEWAY_IP}:{MODBUS_GATEWAY_PORT}...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect((MODBUS_GATEWAY_IP, MODBUS_GATEWAY_PORT))
            print(f"✅ 连接成功")
            
            print(f"📤 发送 Modbus 请求...")
            sock.sendall(request)
            print(f"✅ 请求已发送")
            
            print(f"📥 等待响应...")
            response = sock.recv(1024)
            sock.close()
            print(f"📥 Modbus 响应 (hex): {response.hex()}")
            
            if len(response) >= 8:
                resp_transaction = unpack('>H', response[0:2])[0]
                resp_protocol = unpack('>H', response[2:4])[0]
                resp_length = unpack('>H', response[4:6])[0]
                resp_unit = response[6]
                resp_func = response[7]
                
                print(f"📊 响应解析:")
                print(f"   - 事务ID: {resp_transaction:04X}")
                print(f"   - 协议ID: {resp_protocol:04X}")
                print(f"   - 长度: {resp_length:04X}")
                print(f"   - 单元ID: {resp_unit:02X}")
                print(f"   - 功能码: {resp_func:02X}")
                
                if resp_func == function_code:
                    print(f"✅ Modbus TCP 控制成功！")
                    return {"success": True, "message": f"{actuator['name']} 控制成功（通过 Modbus TCP）"}
                elif resp_func == (function_code | 0x80):
                    exception_code = response[8] if len(response) > 8 else 0
                    print(f"❌ Modbus 异常: 功能码 {resp_func:02X}, 异常码 {exception_code:02X}")
                    return {"success": False, "message": f"Modbus 异常 (码: {exception_code})"}
                else:
                    print(f"⚠️ 响应功能码不匹配: 期望 {function_code:02X}, 实际 {resp_func:02X}")
            
        except ImportError as e:
            print(f"⚠️ 导入错误: {e}")
        except socket.timeout:
            print(f"❌ Modbus 连接超时")
        except ConnectionRefusedError:
            print(f"❌ Modbus 连接被拒绝")
        except Exception as e:
            print(f"❌ Modbus 控制错误: {e}")
            import traceback
            traceback.print_exc()
        
        return None
        
    except Exception as e:
        print(f"❌ Modbus 控制失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def control_actuator_gateway(api_tag, value):
    """通过本地网关控制执行器"""
    try:
        print(f"\n🎮 通过网关控制执行器: {api_tag} = {value}")
        
        if api_tag not in ACTUATORS:
            raise Exception(f"未知的执行器标识: {api_tag}")
        
        actuator = ACTUATORS[api_tag]
        print(f"📡 执行器配置: {actuator}")
        
        modbus_result = control_actuator_modbus(api_tag, value)
        if modbus_result:
            return modbus_result
        
        control_url = f"{GATEWAY_URL}:{GATEWAY_PORT}/api/control"
        headers = {"Content-Type": "application/json"}
        
        control_data = {
            "apiTag": api_tag,
            "value": value,
            "slave": actuator.get("slave", 1),
            "address": actuator.get("addr", 0)
        }
        
        print(f"📡 发送命令到网关: {control_url}")
        print(f"📡 控制数据: {control_data}")
        
        resp = http_post(control_url, headers, control_data, timeout=5)
        if resp:
            print(f"📥 网关响应: {resp}")
            result = json.loads(resp)
            if result.get("success", True):
                print(f"✅ 网关控制成功！")
                return {"success": True, "message": f"{actuator['name']} 控制成功（通过网关）"}
        
        print(f"⚠️ 网关HTTP API未响应，尝试通过云平台...")
        return None
        
    except Exception as e:
        print(f"❌ 网关控制失败: {e}")
        return None

def control_actuator(api_tag, value):
    """控制执行器 - 优先通过云平台控制（远程访问时使用）"""
    try:
        print(f"\n🎮 控制执行器: {api_tag} = {value}")
        
        if api_tag not in ACTUATORS:
            return {"success": False, "message": f"未知的执行器标识: {api_tag}"}
        
        print(f"☁️ 优先通过云平台控制执行器")
        return control_actuator_cloud(api_tag, value)
        
    except Exception as e:
        print(f"❌ 控制执行器失败: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "message": str(e)}

def control_actuator_with_fallback(api_tag, value):
    """带降级策略的执行器控制"""
    try:
        print(f"\n🎮 带降级策略控制执行器: {api_tag} = {value}")
        
        gateway_result = control_actuator_gateway(api_tag, value)
        if gateway_result and gateway_result["success"]:
            return gateway_result
        
        print(f"🔄 网关控制失败或不可用，尝试通过云平台...")
        
        return control_actuator_cloud(api_tag, value)
        
    except Exception as e:
        print(f"❌ 带降级策略控制失败: {e}")
        return {"success": False, "message": str(e)}

def control_actuator_cloud(api_tag, value):
    """通过云平台控制执行器"""
    try:
        print(f"\n☁️ 通过云平台控制执行器: {api_tag} = {value}")
        
        access_token = get_cloud_access_token()
        device_id, device_name = get_cloud_device_info(access_token)
        
        # 正确的 NLE Cloud API：/Cmds，参数在 URL，值在 Body
        command_url = f"{CLOUD_API_URL}/Cmds?deviceId={device_id}&apiTag={api_tag}"
        headers = {
            "AccessToken": access_token,
            "Content-Type": "application/json"
        }
        
        print(f"📡 发送命令到: {command_url}")
        print(f"📡 发送值: {value}")
        
        # 值直接作为 Body 发送（不是 JSON）
        command_resp = http_post_raw(command_url, headers, str(value))
        if not command_resp:
            raise Exception("命令发送请求失败")
        
        command_result = json.loads(command_resp)
        print(f"📥 命令响应: {command_result}")
        
        if command_result.get("StatusCode") != 0:
            raise Exception(f"命令执行失败: {command_result.get('Msg', '未知错误')}")
        
        print(f"✅ 命令发送成功（通过云平台）！")
        return {"success": True, "message": "命令发送成功（通过云平台）"}
        
    except Exception as e:
        print(f"❌ 控制执行器失败: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "message": str(e)}

def get_from_cloud():
    """从云平台获取数据"""
    try:
        print("\n🔄 尝试从云平台获取数据...")
        
        access_token = get_cloud_access_token()
        print(f"✅ 登录成功！Token获取成功")
        
        device_id, device_name = get_cloud_device_info(access_token)
        print(f"✅ 设备ID: {device_id}, 设备名称: {device_name}")
        
        headers = {"AccessToken": access_token}
        
        data_url = f"{CLOUD_API_URL}/Devices/Datas?devIds={device_id}"
        
        data_resp = http_get(data_url, headers)
        if not data_resp:
            raise Exception("获取传感器数据失败")
        
        data_result = json.loads(data_resp)
        print(f"📥 传感器数据响应: {data_result}")
        
        if data_result.get("StatusCode") != 0 or not data_result.get("ResultObj"):
            raise Exception(f"获取数据失败: {data_result.get('Msg', '未知错误')}")
        
        device_data = data_result["ResultObj"][0]
        print(f"✅ 设备数据: {device_data}")
        
        sensor_values = {}
        datas = device_data.get("Datas", [])
        print(f"📊 原始传感器列表: {datas}")
        
        if not datas:
            print("⚠️ 警告：设备未上报任何传感器数据")
            raise Exception("设备离线，无数据上报")
        
        # 检查数据时间戳
        latest_time = None
        for sensor in datas:
            if "RecordTime" in sensor:
                if latest_time is None or sensor["RecordTime"] > latest_time:
                    latest_time = sensor["RecordTime"]
        
        # 检查数据是否过时（超过5分钟）
        if latest_time:
            from datetime import datetime
            record_time = datetime.strptime(latest_time, "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff_minutes = (now - record_time).total_seconds() / 60
            if diff_minutes > 5:
                print(f"⚠️ 警告：数据已过时 {diff_minutes:.1f} 分钟")
                raise Exception(f"设备离线，数据更新已超过5分钟")
        
        for sensor in datas:
            sensor_values[sensor["ApiTag"]] = sensor["Value"]
            print(f"   - {sensor['ApiTag']}: {sensor['Value']}")
        
        temp_val_raw = sensor_values.get("m_wendu", sensor_values.get("m_multi_temp", sensor_values.get("temp", sensor_values.get("temperature"))))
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
        return None

def get_sensor_data():
    """优先从云平台获取，离线则返回全0数据"""
    print("\n=================== 获取传感器数据 ===================")
    
    max_retries = 3
    for retry in range(max_retries):
        print(f"🔄 云平台连接尝试 {retry + 1}/{max_retries}...")
        try:
            cloud_data = get_from_cloud()
            if cloud_data:
                # 检查返回的数据是否全为0（如果是，说明设备离线）
                all_zero = (
                    cloud_data.get("温度", 0) == 0 and
                    cloud_data.get("湿度", 0) == 0 and
                    cloud_data.get("PM2.5", 0) == 0 and
                    cloud_data.get("风速", 0) == 0 and
                    cloud_data.get("光照", 0) == 0 and
                    cloud_data.get("大气压", 0) == 0
                )
                if all_zero:
                    print("⚠️ 云平台返回全0数据，认为设备离线")
                    break
                print("✅ 云平台连接成功，使用云平台数据")
                return cloud_data, "云平台"
        except Exception as e:
            print(f"⚠️ 第 {retry + 1} 次连接失败: {e}")
        if retry < max_retries - 1:
            time.sleep(3)
    
    print("⚠️ 云平台离线，返回默认数据")
    return {
        "温度": 0,
        "湿度": 0,
        "PM2.5": 0,
        "风速": 0,
        "光照": 0,
        "大气压": 0
    }, "云平台离线"

def ai_analysis(sensor_data):
    prompt = f"""【专业身份】你是河西走廊（张掖）玉米制种智能保育与风险预警系统的高级农艺AI专家，精通寒旱区玉米育种技术。

【地理位置特征】张掖市位于甘肃省西北部，祁连山北麓，属温带大陆性干旱气候：
- 海拔：1200-2500米
- 年均气温：6-8℃
- 年降水量：100-200mm（主要集中在7-9月）
- 日照充足：年日照时数3000-3200小时
- 昼夜温差大：可达15-20℃
- 春季多风沙，秋季易早霜

【玉米制种关键期】种子生产分为4个关键期：
1. 播种-出苗期（4月下旬-5月中旬）：需稳定≥10℃
2. 苗期-拔节期（5月下旬-6月）：需充足光照，控温≤32℃
3. 授粉-灌浆期（7-8月）：关键期，需温度20-28℃，湿度50-70%
4. 成熟-收获期（9月）：需温度15-25℃，避免早霜

【当前传感器数据】
- 环境温度：{sensor_data['温度']}℃
- 环境湿度：{sensor_data['湿度']}%
- PM2.5浓度：{sensor_data['PM2.5']}μg/m³
- 环境风速：{sensor_data['风速']}m/s
- 环境光照：{sensor_data['光照']}lux
- 大气压力：{sensor_data['大气压']}hPa

【分析要求】请从以下5个维度进行专业分析：

1. 【环境状态评估】（30字）
   - 综合评价当前环境对玉米制种的适宜程度
   - 考虑张掖寒旱区特点：高温胁迫/低温冻害/干旱风险/风沙影响

2. 【关键指标预警】（50字）
   - 识别超出玉米制种适宜范围的关键指标
   - 标注具体风险等级（轻度/中度/重度）和可能影响
   - 参考值：温度适宜18-30℃，湿度40-70%，光照≥10000lux

3. 【风险预警分析】（50字）
   - 结合当前季节和气象条件，预测可能发生的农业风险
   - 考虑：霜冻/热害/干旱/病虫害/授粉障碍等
   - 结合张掖特殊气候条件（昼夜温差大、蒸发量大等）

4. 【农事操作建议】（60字）
   - 给出具体、可操作的温室调控建议
   - 包括：通风/遮阳/加温/灌溉/病虫害防治等措施
   - 考虑设备控制（风扇、灯光、门控等）

5. 【专家提示】（40字）
   - 提供针对河西走廊玉米制种的特色管理建议
   - 强调：张掖地区的节水灌溉、春季防风沙、秋季防早霜等措施

【输出格式】
请按以下格式输出，简洁专业，每项不超过规定字数：
🌡️ 环境评估：[30字内]
⚠️ 指标预警：[50字内]
🔴 风险预警：[50字内]
🌾 农事建议：[60字内]
💡 专家提示：[40字内]"""

    headers = {"Authorization": f"Bearer {DEEPSEEK_KEY}", "Content-Type": "application/json"}
    body = {"model": "deepseek-chat", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3}

    try:
        resp = http_post("https://api.deepseek.com/chat/completions", headers, body)
        if not resp:
            return "⚠️ AI服务连接异常，请检查网络"
        res = json.loads(resp)
        return res["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"❌ AI分析失败: {e}")
        import traceback
        traceback.print_exc()
        return "⚠️ AI分析服务暂时不可用"

@app.route("/")
def index():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template("index.html")

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password', '')
        
        if session.get('attempts', 0) >= MAX_ATTEMPTS:
            return render_template('login.html', error="登录尝试次数过多，请稍后再试！", attempts_left=0, locked=True)
        
        if password == LOGIN_PASSWORD:
            session['logged_in'] = True
            session['attempts'] = 0
            return redirect(url_for('index'))
        else:
            session['attempts'] = session.get('attempts', 0) + 1
            attempts_left = MAX_ATTEMPTS - session['attempts']
            return render_template('login.html', error=f"密码错误！还剩 {attempts_left} 次机会", attempts_left=attempts_left)
    
    return render_template('login.html')

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route("/test")
def test():
    return "服务器运行正常！"

@app.route("/camera")
def camera():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return app.send_static_file('camera_test.html')

@app.route("/api/data")
def data():
    if not session.get('logged_in'):
        return jsonify({"error": "未登录"}), 401
    
    print("📥 收到 /api/data 请求")
    sensor, source = get_sensor_data()
    
    # 如果云平台离线，不进行AI分析
    if source == "云平台离线":
        ai = "⚠️ 云平台设备离线，AI分析暂停"
    else:
        ai = ai_analysis(sensor)
    
    result = {"sensor": sensor, "ai": ai, "source": source}
    print(f"📤 返回数据: {result}")
    return jsonify(result)

@app.route("/api/data/cloud")
def data_cloud():
    sensor, _ = get_from_cloud(), "cloud"
    ai = ai_analysis(sensor)
    return jsonify({"sensor": sensor, "ai": ai, "source": "cloud"})

@app.route("/api/data/gateway")
def data_gateway():
    sensor, _ = get_from_gateway(), "gateway"
    ai = ai_analysis(sensor)
    return jsonify({"sensor": sensor, "ai": ai, "source": "gateway"})

@app.route("/api/actuator/control", methods=["POST"])
def actuator_control():
    """控制执行器"""
    if not session.get('logged_in'):
        return jsonify({"success": False, "message": "未登录"}), 401
    
    data = request.get_json()
    api_tag = data.get("api_tag")
    value = data.get("value")
    
    print(f"\n\n📥 收到执行器控制请求: api_tag={api_tag}, value={value}")
    
    if not api_tag or value is None:
        print("❌ 参数不完整")
        return jsonify({"success": False, "message": "参数不完整"})
    
    result = control_actuator(api_tag, value)
    print(f"📤 控制结果: {result}")
    return jsonify(result)

@app.route("/api/actuators", methods=["GET"])
def get_actuators():
    """获取执行器配置"""
    if not session.get('logged_in'):
        return jsonify({"success": False, "message": "未登录"}), 401
    
    return jsonify({"success": True, "actuators": ACTUATORS})

if __name__ == "__main__":
    # 本地开发使用 0.0.0.0 监听所有网卡
    app.run(host="0.0.0.0", port=5000, debug=True)

