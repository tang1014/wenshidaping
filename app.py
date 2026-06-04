
from flask import Flask, request, redirect, render_template, jsonify, send_from_directory
from config import Config
from alipay_utils import Alipay
import uuid
import logging
import os
from ultralytics import YOLO
import cv2

app = Flask(__name__)
app.config.from_object(Config)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

UPLOAD_FOLDER = os.path.join('static', 'uploads')
RESULT_FOLDER = os.path.join('static', 'results')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULT_FOLDER'] = RESULT_FOLDER

model = YOLO('yolov8n.pt')

alipay = Alipay(
    app_id=app.config['ALIPAY_APP_ID'],
    private_key=app.config['ALIPAY_PRIVATE_KEY'],
    public_key=app.config['ALIPAY_PUBLIC_KEY'],
    gateway=app.config['ALIPAY_GATEWAY'],
    notify_url=app.config['ALIPAY_NOTIFY_URL'],
    return_url=app.config['ALIPAY_RETURN_URL'],
    sign_type=app.config['ALIPAY_SIGN_TYPE'],
    charset=app.config['ALIPAY_CHARSET']
)

orders = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/pay/page', methods=['GET', 'POST'])
def page_pay():
    if request.method == 'POST':
        subject = request.form.get('subject', '测试商品')
        total_amount = request.form.get('total_amount', '0.01')
        out_trade_no = str(uuid.uuid4())
        
        orders[out_trade_no] = {
            'subject': subject,
            'total_amount': total_amount,
            'status': 'pending'
        }
        
        pay_url = alipay.page_pay(
            subject=subject,
            out_trade_no=out_trade_no,
            total_amount=total_amount
        )
        
        logger.info(f'创建电脑网站支付订单: {out_trade_no}, 金额: {total_amount}')
        return redirect(pay_url)
    
    return render_template('page_pay.html')

@app.route('/pay/wap', methods=['GET', 'POST'])
def wap_pay():
    if request.method == 'POST':
        subject = request.form.get('subject', '测试商品')
        total_amount = request.form.get('total_amount', '0.01')
        out_trade_no = str(uuid.uuid4())
        
        orders[out_trade_no] = {
            'subject': subject,
            'total_amount': total_amount,
            'status': 'pending'
        }
        
        pay_url = alipay.wap_pay(
            subject=subject,
            out_trade_no=out_trade_no,
            total_amount=total_amount
        )
        
        logger.info(f'创建手机网站支付订单: {out_trade_no}, 金额: {total_amount}')
        return redirect(pay_url)
    
    return render_template('wap_pay.html')

@app.route('/alipay/notify', methods=['POST'])
def alipay_notify():
    data = request.form.to_dict()
    
    logger.info(f'收到支付宝异步通知: {data}')
    
    if alipay.verify_notify(data):
        out_trade_no = data.get('out_trade_no')
        trade_status = data.get('trade_status')
        
        if trade_status in ['TRADE_SUCCESS', 'TRADE_FINISHED']:
            if out_trade_no in orders:
                orders[out_trade_no]['status'] = 'success'
                logger.info(f'订单 {out_trade_no} 支付成功')
        
        return 'success'
    else:
        logger.warning(f'异步通知验签失败: {data}')
        return 'fail'

@app.route('/alipay/return')
def alipay_return():
    data = request.args.to_dict()
    
    logger.info(f'收到支付宝同步返回: {data}')
    
    if alipay.verify_notify(data):
        out_trade_no = data.get('out_trade_no')
        total_amount = data.get('total_amount')
        trade_no = data.get('trade_no')
        
        return render_template('return.html', 
                             out_trade_no=out_trade_no,
                             total_amount=total_amount,
                             trade_no=trade_no)
    else:
        return render_template('return.html', error='验签失败')

@app.route('/order/query/&lt;out_trade_no&gt;')
def order_query(out_trade_no):
    result = alipay.query(out_trade_no=out_trade_no)
    return jsonify(result)

@app.route('/orders')
def order_list():
    return jsonify(orders)

if __name__ == '__main__':
    app.run(debug=True, port=5000)

