#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
温室智能监控系统毕业设计开题报告生成脚本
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
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return heading

def add_paragraph(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.font.size = Pt(12)
    return p

def main():
    print("正在生成开题报告文档...")
    
    doc = Document()
    doc.styles['Normal'].font.name = '微软雅黑'
    doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    
    add_heading(doc, '毕业设计开题报告', level=0)
    
    add_heading(doc, '一、选题背景及意义', level=1)
    add_paragraph(doc, '河西走廊作为我国重要的玉米制种基地，其特殊的干旱气候和大温差环境对温室种植管理提出了更高要求。传统温室管理主要依靠人工经验判断，存在响应滞后、数据采集不精确等问题。随着物联网和人工智能技术的快速发展，将智能监控系统应用于农业生产已成为必然趋势。本项目针对张掖地区玉米制种的实际需求，开发一套集环境监测、远程控制、智能分析于一体的温室智能监控系统，具有重要的应用价值。')
    
    add_heading(doc, '二、国内外研究现状', level=1)
    add_paragraph(doc, '在国外，以荷兰、以色列为代表的设施农业强国已实现温室的高度智能化，通过传感器网络、AI决策系统实现精准农业。国内方面，近年来智慧农业发展迅速，但针对西北干旱地区玉米制种的专用系统还较少。现有系统多为通用型，缺乏对特定作物和地域的深度适配。本项目将NLE物联网云平台、DeepSeek AI与本地控制相结合，构建更符合张掖实际需求的解决方案。')
    
    add_heading(doc, '三、研究目标与内容', level=1)
    add_paragraph(doc, '研究目标：开发一套可实际部署的温室智能监控系统，实现环境参数实时监测、设备远程控制、智能分析建议等功能。研究内容包括：1.传感器数据采集与云平台对接，实现温度、湿度、光照、PM2.5、风速、大气压的实时监测；2.基于NLE云平台的执行器远程控制，支持风扇、路灯、报警灯、温室大门的开关操作；3.集成DeepSeek AI进行环境分析，针对玉米制种提供专业化农事建议；4.云平台离线检测与智能降级处理，确保系统稳定性。')
    
    add_heading(doc, '四、拟采用的研究方法', level=1)
    add_paragraph(doc, '本项目采用Python Flask作为后端框架，使用NLE云平台提供物联网接入服务，DeepSeek API提供AI分析能力。前端采用HTML5+CSS3+JavaScript实现响应式界面。系统架构上，采用前后端分离设计，通过RESTful API进行数据交互。部署方面，选用阿里云ECS服务器，使用Nginx作为反向代理，Gunicorn作为WSGI服务器，确保系统稳定运行。同时设计三层离线检测机制（连接超时、数据时间戳、全0数据检测），提高系统可靠性。')
    
    add_heading(doc, '五、预期成果和创新点', level=1)
    add_paragraph(doc, '预期成果：完成一套可运行的温室智能监控系统，已部署在阿里云服务器并通过实际测试。创新点包括：1.针对张掖玉米制种设计的专业AI分析提示词，提供更贴合实际的农事建议；2.三层云平台离线检测机制，提高系统鲁棒性；3.优先云平台、降级本地控制的策略，兼顾远程访问和本地可靠性；4.简洁美观的响应式界面，支持PC和移动端访问。项目成果已基本完成，具备实际应用价值。')
    
    add_heading(doc, '六、研究进度安排', level=1)
    add_paragraph(doc, '第1-2周：需求分析与技术选型，完成项目架构设计；第3-4周：本地开发环境搭建，完成传感器数据采集模块开发；第5-6周：执行器控制功能开发，完成与NLE云平台对接；第7-8周：AI分析模块集成，完成前端界面开发；第9-10周：系统部署与测试，部署到阿里云服务器并进行功能验证；第11-12周：系统优化与完善，撰写毕业设计论文。截至目前，系统开发工作已基本完成，进入测试优化阶段。')
    
    output_path = 'd:\\TRAE\\flask\\毕业设计开题报告_新版.docx'
    doc.save(output_path)
    print(f'✓ 开题报告已成功生成：{output_path}')

if __name__ == '__main__':
    main()
