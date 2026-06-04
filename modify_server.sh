#!/bin/bash

# 备份原文件
cp /var/www/greenhouse/server.py /var/www/greenhouse/server.py.bak

# 使用Python脚本替换函数
python3 << 'PYTHON_EOF'
import re

with open('/var/www/greenhouse/server.py', 'r') as f:
    content = f.read()

# 定义新的control_actuator函数
new_function = '''def control_actuator(api_tag, value):
    """控制执行器 - 优先通过云平台控制（远程访问时使用）"""
    try:
        print(f"\\n🎮 控制执行器: {api_tag} = {value}")
        
        if api_tag not in ACTUATORS:
            return {"success": False, "message": f"未知的执行器标识: {api_tag}"}
        
        print(f"☁️ 优先通过云平台控制执行器")
        return control_actuator_cloud(api_tag, value)
        
    except Exception as e:
        print(f"❌ 控制执行器失败: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "message": str(e)}

def control_actuator_with_fallback'''

# 使用正则表达式替换
pattern = r'def control_actuator\(api_tag, value\):.*?def control_actuator_with_fallback'
content = re.sub(pattern, new_function, content, flags=re.DOTALL)

with open('/var/www/greenhouse/server.py', 'w') as f:
    f.write(content)

print("✅ 函数替换成功！")
PYTHON_EOF

# 验证修改
echo "验证修改结果:"
grep -A 5 "def control_actuator" /var/www/greenhouse/server.py | head -10
