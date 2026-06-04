#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
温室智能监控系统项目完成报告生成脚本
"""

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
except ImportError:
    print("错误：未安装 python-docx 库")
    print("请运行: pip install python-docx")
    exit(1)

def add_heading(doc, text, level=1):
    """添加标题"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return heading

def add_paragraph(doc, text, bold=False, italic=False):
    """添加段落"""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.font.size = Pt(12)
    if bold:
        run.font.bold = True
    if italic:
        run.font.italic = True
    return p

def add_list_item(doc, text, level=0):
    """添加列表项"""
    p = doc.add_paragraph(text, style='List Bullet')
    for run in p.runs:
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        run.font.size = Pt(12)
    if level > 0:
        p.paragraph_format.left_indent = Inches(0.3 * level)
    return p

def add_code_block(doc, code):
    """添加代码块"""
    p = doc.add_paragraph()
    run = p.add_run(code)
    run.font.name = 'Courier New'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Courier New')
    run.font.size = Pt(10)
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.line_spacing = 1.0
    return p

def main():
    print("正在生成 Word 文档...")
    
    # 创建文档
    doc = Document()
    
    # 设置文档默认字体
    doc.styles['Normal'].font.name = '微软雅黑'
    doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    
    # 标题
    add_heading(doc, '温室智能监控系统开发完成过程', level=0)
    
    # 一、项目背景与目标
    add_heading(doc, '一、项目背景与目标', level=1)
    add_paragraph(doc, '项目旨在开发一套基于物联网技术的温室智能监控与风险预警系统，针对张掖地区玉米制种的特殊环境需求，实现远程监测、智能分析与设备控制功能。')
    
    add_paragraph(doc, '核心功能目标：', bold=True)
    add_list_item(doc, '实时监测温室内温度、湿度、PM2.5、风速、光照、大气压等环境参数')
    add_list_item(doc, '通过云平台远程控制风扇、路灯、报警灯、温室大门等执行设备')
    add_list_item(doc, '接入 DeepSeek AI 进行环境分析和农事建议')
    add_list_item(doc, '实现云平台离线检测与智能降级处理')
    add_list_item(doc, '部署到阿里云服务器实现远程访问')
    
    # 二、技术选型与架构设计
    add_heading(doc, '二、技术选型与架构设计', level=1)
    
    add_heading(doc, '技术栈', level=2)
    add_list_item(doc, '后端框架：Python Flask（轻量级 Web 框架）')
    add_list_item(doc, '前端技术：HTML5 + CSS3 + JavaScript')
    add_list_item(doc, '云平台：NLE Cloud（物联网云平台）')
    add_list_item(doc, 'AI分析：DeepSeek API')
    add_list_item(doc, '部署环境：阿里云 ECS + Nginx + Gunicorn')
    add_list_item(doc, '通信协议：Modbus TCP（用于硬件设备通信）')
    
    add_heading(doc, '系统架构', level=2)
    add_paragraph(doc, '用户浏览器 → Nginx（反向代理） → Gunicorn → Flask应用 → NLE云平台 → 硬件设备')
    add_paragraph(doc, '                                                      ↓')
    add_paragraph(doc, '                                                DeepSeek API')
    
    # 三、本地开发阶段
    add_heading(doc, '三、本地开发阶段', level=1)
    
    add_heading(doc, '1. 项目初始化', level=2)
    add_list_item(doc, '创建 Flask 基础应用结构')
    add_list_item(doc, '配置路由和基础页面')
    add_list_item(doc, '实现登录认证功能（密码：200514）')
    add_list_item(doc, '添加登录失败次数限制（最多5次）')
    
    add_heading(doc, '2. 传感器数据获取模块', level=2)
    add_paragraph(doc, '开发 get_from_cloud() 函数，实现从 NLE 云平台获取实时传感器数据：')
    add_list_item(doc, '获取访问令牌（AccessToken）')
    add_list_item(doc, '通过设备标签（Tag）查找设备ID')
    add_list_item(doc, '调用云平台API获取传感器数据')
    add_list_item(doc, '实现数据时间戳检查，超过5分钟认为设备离线')
    
    add_heading(doc, '3. 执行器控制功能', level=2)
    add_list_item(doc, '设计执行器配置字典，定义风扇、路灯、报警灯、大门等设备的 Modbus 地址')
    add_list_item(doc, '开发 control_actuator_cloud() 函数，优先通过云平台控制')
    add_list_item(doc, '实现 control_actuator_modbus() 函数，作为本地备用控制方案')
    
    add_heading(doc, '4. AI分析模块', level=2)
    add_list_item(doc, '设计针对张掖玉米制种的专业提示词（Prompt）')
    add_list_item(doc, '集成 DeepSeek API')
    add_paragraph(doc, '实现 5 个维度的环境分析：')
    add_list_item(doc, '环境状态评估', level=1)
    add_list_item(doc, '关键指标预警', level=1)
    add_list_item(doc, '风险预警分析', level=1)
    add_list_item(doc, '农事操作建议', level=1)
    add_list_item(doc, '专家提示', level=1)
    
    add_heading(doc, '5. 前端界面开发', level=2)
    add_list_item(doc, '设计响应式界面，适配各种屏幕尺寸')
    add_list_item(doc, '实现全屏显示功能')
    add_list_item(doc, '开发实时数据刷新（15秒自动刷新）')
    add_list_item(doc, '实现执行器控制按钮和状态反馈')
    
    # 四、云平台离线检测功能优化
    add_heading(doc, '四、云平台离线检测功能优化', level=1)
    add_paragraph(doc, '这是项目中的关键优化环节，经历了多次迭代：')
    
    add_heading(doc, '优化一：基础离线检测', level=2)
    add_paragraph(doc, '最初版本：检测云平台连接超时，返回默认数据')
    add_paragraph(doc, '缺点：云平台连接成功但设备未上报数据时无法识别')
    
    add_heading(doc, '优化二：数据时间戳检查', level=2)
    add_code_block(doc, '''# 检查数据是否过时（超过5分钟）
if latest_time:
    record_time = datetime.strptime(latest_time, "%Y-%m-%d %H:%M:%S")
    now = datetime.now()
    diff_minutes = (now - record_time).total_seconds() / 60
    if diff_minutes > 5:
        raise Exception(f"设备离线，数据更新已超过5分钟")''')
    
    add_heading(doc, '优化三：全0数据检查（最终方案）', level=2)
    add_paragraph(doc, '根据实际测试发现，设备离线时云平台可能返回全0数据。在 get_sensor_data() 中增加检查：')
    add_code_block(doc, '''# 检查返回的数据是否全为0（如果是，说明设备离线）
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
    break''')
    
    # 五、前端数据来源显示优化
    add_heading(doc, '五、前端数据来源显示优化', level=1)
    add_paragraph(doc, '修改 updateSourceBadge() 函数，正确处理后端返回的中文来源值：')
    add_list_item(doc, '"云平台" → 显示 "☁️ 云平台"')
    add_list_item(doc, '"云平台离线" → 显示 "⚠️ 云平台离线"，并且禁用执行器按钮')
    add_list_item(doc, '"网关" → 显示 "📶 本地网关"')
    add_paragraph(doc, '同时，当云平台离线时，在执行器控制区域显示红色提示信息。')
    
    # 六、阿里云服务器部署
    add_heading(doc, '六、阿里云服务器部署', level=1)
    
    add_heading(doc, '1. 环境准备', level=2)
    add_list_item(doc, '购买阿里云 ECS 服务器（Ubuntu 系统）')
    add_list_item(doc, '配置安全组，开放 80 端口（HTTP）')
    add_list_item(doc, '安装 Python3、Nginx、Gunicorn')
    
    add_heading(doc, '2. 项目上传与配置', level=2)
    add_list_item(doc, '项目目录：/var/www/greenhouse')
    add_list_item(doc, '配置 Python 虚拟环境：/var/www/greenhouse/venv')
    add_list_item(doc, '安装依赖：Flask, Flask-CORS 等')
    
    add_heading(doc, '3. 服务配置', level=2)
    add_paragraph(doc, '创建 greenhouse.service 系统服务：')
    add_code_block(doc, '''[Unit]
Description=Greenhouse Monitoring System
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/greenhouse
ExecStart=/var/www/greenhouse/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 server:app
Restart=always

[Install]
WantedBy=multi-user.target''')
    
    add_paragraph(doc, '配置 Nginx 反向代理：')
    add_code_block(doc, '''server {
    listen 80;
    server_name 8.137.198.157;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}''')
    
    add_heading(doc, '4. 部署问题解决', level=2)
    add_list_item(doc, '502 Bad Gateway：检查 Nginx 配置中的 proxy_pass 端口，从 8000 修正为 5000')
    add_list_item(doc, '服务启动失败：修复 server.py 中的语法错误和缩进问题')
    add_list_item(doc, '文件传输问题：解决 SSH 配置和权限问题，确保可以正常上传文件')
    
    # 七、最终功能验证
    add_heading(doc, '七、最终功能验证', level=1)
    
    add_heading(doc, '测试场景1：云平台在线', level=2)
    add_list_item(doc, '✅ 传感器数据正常显示（非0值）')
    add_list_item(doc, '✅ 数据来源显示 "☁️ 云平台"')
    add_list_item(doc, '✅ AI 分析正常工作')
    add_list_item(doc, '✅ 执行器按钮可用，可以远程控制')
    
    add_heading(doc, '测试场景2：云平台离线', level=2)
    add_list_item(doc, '✅ 传感器数据全部显示为 0')
    add_list_item(doc, '✅ 数据来源显示 "⚠️ 云平台离线"（橙色标签）')
    add_list_item(doc, '✅ AI 分析显示 "⚠️ 云平台设备离线，AI分析暂停"')
    add_list_item(doc, '✅ 执行器按钮被禁用（变灰）')
    add_list_item(doc, '✅ 执行器区域显示红色提示信息')
    
    # 八、项目文件结构
    add_heading(doc, '八、项目文件结构', level=1)
    add_code_block(doc, '''/var/www/greenhouse/
├── server.py                          # 主应用文件
├── venv/                              # Python 虚拟环境
├── templates/
│   ├── index.html                     # 主页面
│   └── login.html                     # 登录页面
└── static/
    └── shuju.png                      # 背景图片''')
    
    # 九、核心代码亮点
    add_heading(doc, '九、核心代码亮点', level=1)
    
    add_heading(doc, '1. 执行器控制降级策略', level=2)
    add_code_block(doc, '''def control_actuator(api_tag, value):
    """控制执行器 - 优先通过云平台控制（远程访问时使用）"""
    try:
        print(f"☁️ 优先通过云平台控制执行器")
        return control_actuator_cloud(api_tag, value)
    except Exception as e:
        print(f"❌ 云平台控制失败，尝试其他方式...")
        # 备用方案...''')
    
    add_heading(doc, '2. 云平台离线智能检测', level=2)
    add_paragraph(doc, '三重检测机制：')
    add_list_item(doc, '连接超时检测')
    add_list_item(doc, '数据时间戳检测（5分钟）')
    add_list_item(doc, '全0数据检测')
    
    add_heading(doc, '3. AI 提示词专业化', level=2)
    add_paragraph(doc, '针对张掖地区特点定制：')
    add_list_item(doc, '考虑干旱气候、昼夜温差大等特点')
    add_list_item(doc, '针对玉米制种关键期设计分析维度')
    add_list_item(doc, '提供可操作的农事建议')
    
    # 十、项目完成总结
    add_heading(doc, '十、项目完成总结', level=1)
    add_paragraph(doc, '经过多轮开发、测试和优化，项目最终成功实现了所有预定目标：')
    add_list_item(doc, '✅ 实时传感器数据监测（温度、湿度、PM2.5、风速、光照、大气压）')
    add_list_item(doc, '✅ 云平台优先的远程设备控制')
    add_list_item(doc, '✅ 基于 DeepSeek 的智能环境分析')
    add_list_item(doc, '✅ 完善的云平台离线检测与处理')
    add_list_item(doc, '✅ 安全的登录认证机制')
    add_list_item(doc, '✅ 稳定的阿里云服务器部署')
    add_list_item(doc, '✅ 响应式友好的用户界面')
    add_paragraph(doc, '')
    add_paragraph(doc, '项目已可投入实际使用，为河西走廊玉米制种提供智能化的环境监测与风险预警服务。')
    
    # 保存文档
    output_path = 'd:\\TRAE\\flask\\温室智能监控系统开发完成过程.docx'
    doc.save(output_path)
    print(f'✓ 文档已成功生成：{output_path}')

if __name__ == '__main__':
    main()
