
import os

class Config:
    # Flask 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # 支付宝配置
    ALIPAY_APP_ID = os.environ.get('ALIPAY_APP_ID') or 'your_app_id'
    ALIPAY_PRIVATE_KEY = os.environ.get('ALIPAY_PRIVATE_KEY') or '''your_private_key'''
    ALIPAY_PUBLIC_KEY = os.environ.get('ALIPAY_PUBLIC_KEY') or '''your_alipay_public_key'''
    
    # 支付宝网关
    ALIPAY_GATEWAY = 'https://openapi.alipay.com/gateway.do'
    # 沙箱环境
    # ALIPAY_GATEWAY = 'https://openapi-sandbox.dl.alipaydev.com/gateway.do'
    
    # 回调地址
    ALIPAY_NOTIFY_URL = os.environ.get('ALIPAY_NOTIFY_URL') or 'http://your-domain.com/alipay/notify'
    ALIPAY_RETURN_URL = os.environ.get('ALIPAY_RETURN_URL') or 'http://your-domain.com/alipay/return'
    
    # 签名方式
    ALIPAY_SIGN_TYPE = 'RSA2'
    
    # 字符编码
    ALIPAY_CHARSET = 'utf-8'
    
    # 应用公钥证书路径（可选，使用证书模式时需要）
    ALIPAY_APP_CERT_PATH = None
    ALIPAY_ALIPAY_CERT_PATH = None
    ALIPAY_ALIPAY_ROOT_CERT_PATH = None

