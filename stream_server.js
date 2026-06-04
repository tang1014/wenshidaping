const WebSocket = require('ws');
const { spawn } = require('child_process');

// RTSP地址 - TP-LINK摄像头
const rtspUrl = 'rtsp://admin:admin@172.18.6.100:554/stream1';

// 存储所有连接的客户端
let clients = [];

// 启动 FFmpeg 转码
console.log('正在启动 FFmpeg 转码...');
console.log('RTSP地址:', rtspUrl);

const ffmpeg = spawn('ffmpeg', [
    '-rtsp_transport', 'tcp',
    '-i', rtspUrl,
    '-f', 'mpegts',
    '-c:v', 'mpeg1video',
    '-b:v', '800k',
    '-r', '25',
    '-an',
    'pipe:1'
]);

// 监听 FFmpeg 输出 - 转发给所有客户端
ffmpeg.stdout.on('data', (data) => {
    clients.forEach((ws) => {
        if (ws.readyState === 1) {
            ws.send(data);
        }
    });
});

ffmpeg.stderr.on('data', (data) => {
    const output = data.toString();
    // 只在调试时打印，避免刷屏
    if (output.includes('frame=')) {
        process.stdout.write('.');
    } else {
        console.log('FFmpeg:', output);
    }
});

ffmpeg.on('close', (code) => {
    console.log('\nFFmpeg 退出，代码:', code);
});

// 创建 WebSocket 服务器
const wss = new WebSocket.Server({ port: 8080 });
console.log('流媒体服务器已启动，端口 8080');
console.log('请在浏览器打开主页面查看摄像头');

wss.on('connection', (ws) => {
    console.log('客户端已连接');
    clients.push(ws);
    
    ws.on('close', () => {
        console.log('客户端已断开');
        clients = clients.filter(c => c !== ws);
    });
    
    ws.on('error', (err) => {
        console.log('WebSocket错误:', err);
    });
});
