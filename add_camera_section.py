# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
import sys
import io

# 设置标准输出编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 读取论文
doc = Document(r'd:\TRAE\flask\温室智能监控系统毕业论文.docx')

# 新的4.6节内容
new_section = """4.6 视频监控实现

4.6.1 技术选型

本系统采用TP-LINK TL-IPC43CA全彩网络摄像机作为视频监控设备，该设备支持300万像素、4mm焦距，能够满足温室大棚实时监控的需求。视频传输采用RTSP（Real Time Streaming Protocol）实时流协议，通过TCP传输方式确保视频数据的稳定性和完整性。

4.6.2 视频流处理架构

视频流处理采用分层架构设计，主要包括三个核心组件：

（1）摄像头层：TP-LINK TL-IPC43CA摄像机支持RTSP协议输出视频流，默认流地址为rtsp://admin:密码@IP地址:554/stream1，支持2304×1296分辨率、15fps的H.265编码视频输出。

（2）流媒体转换层：采用FFmpeg开源多媒体框架进行视频流格式转换。FFmpeg通过RTSP协议接收摄像头发出的视频流，将其转码为MPEG1视频格式，并通过管道（pipe）输出到标准输出流。该层负责处理视频编解码、音视频分离（禁用音频）、码率控制等核心功能。

（3）WebSocket传输层：采用Node.js作为流媒体服务器，通过WebSocket协议将FFmpeg处理后的视频数据传输到前端浏览器。WebSocket协议支持全双工通信，能够实现视频数据的实时推送，相比传统HTTP轮询方式具有更低的延迟和更高的效率。

4.6.3 关键技术实现

视频流处理的核心代码采用Node.js实现，主要包括以下关键功能：

RTSP转WebSocket流媒体服务器核心逻辑：
ffmpeg -rtsp_transport tcp -i rtsp://admin:密码@IP地址:554/stream1 -f mpegts -c:v mpeg1video -b:v 800k -r 25 -an pipe:1

前端采用JSMpeg库进行视频解码和播放。JSMpeg是一个用JavaScript编写的MPEG1解码器，能够在浏览器中实现高效的视频解码，支持WebSocket作为视频数据源，具有良好的兼容性和性能表现。

4.6.4 系统部署方案

视频监控系统支持两种部署模式：

本地部署模式：流媒体服务器和Web服务器部署在同一台机器上，通过localhost地址进行WebSocket连接，适用于本地局域网环境，视频延迟可控制在1秒以内。

远程访问模式：通过内网穿透技术（如frp或ngrok）将本地流媒体端口映射到公网服务器，实现远程访问。该模式下视频延迟受网络带宽影响，一般在2-5秒范围内。

4.6.5 用户界面集成

视频监控界面采用响应式布局设计，集成在系统主界面右侧区域。界面包含视频播放窗口、连接状态指示器和错误提示信息。当视频流连接失败时，界面会显示提示信息并支持自动重连机制，确保用户体验的连贯性。"""

# 转换为段落列表
new_paragraphs = new_section.split('\n\n')

# 找到插入位置 - 在 '5.1' 之前
insert_idx = 0
for i, para in enumerate(doc.paragraphs):
    text = para.text.strip()
    if text.startswith('五、') or text.startswith('5.') or '系统测试' in text:
        insert_idx = i
        break

print(f"找到插入位置: {insert_idx}")
print(f"该位置段落内容: {doc.paragraphs[insert_idx].text[:50]}...")

# 在找到的位置插入新内容
for i, para_text in enumerate(new_paragraphs):
    # 在insert_idx位置插入，每个新段落都插入到相同位置
    new_para = doc.paragraphs[insert_idx].insert_paragraph_before(para_text)

# 保存到新文件
output_path = r'd:\TRAE\flask\温室智能监控系统毕业论文_新版.docx'
doc.save(output_path)
print(f"论文已更新完成！保存到: {output_path}")
print(f"新增了 {len(new_paragraphs)} 个段落")
