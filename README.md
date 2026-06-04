# 温室智能监控系统

一个基于 Flask 的温室环境监测与执行器控制系统，支持实时传感器数据展示、AI 分析和远程控制。

## 功能特性

- 实时传感器数据监测（温度、湿度、PM2.5、风速、光照、大气压）
- 执行器远程控制
- AI 环境分析与建议
- 视频监控（支持摄像头接入）
- 云平台集成

## 技术栈

**后端**
- Python 3.x
- Flask 框架
- Gunicorn + Nginx（生产环境）

**前端**
- HTML5 + CSS3 + JavaScript

**其他**
- Node.js + FFmpeg（视频流处理）
- WebSocket（实时通信）

## 快速开始

```bash
# 克隆项目
git clone https://github.com/tang1014/wenshidaping.git
cd wenshidaping

# 安装依赖
pip install -r requirements.txt

# 运行
python server.py
```

访问 http://localhost:5000 即可使用。

## 项目结构

```
wenshidaping/
├── server.py           # 主程序
├── stream_server.js    # 视频流服务
├── templates/          # 前端页面
├── static/             # 静态资源
└── requirements.txt    # Python依赖
```
