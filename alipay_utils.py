
import json
import requests
from datetime import datetime
from urllib.parse import quote_plus, unquote_plus
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import base64


class Alipay:
    def __init__(self, app_id, private_key, public_key, gateway, notify_url=None, return_url=None,
                 sign_type='RSA2', charset='utf-8'):
        self.app_id = app_id
        self.private_key = self._format_private_key(private_key)
        self.public_key = self._format_public_key(public_key)
        self.gateway = gateway
        self.notify_url = notify_url
        self.return_url = return_url
        self.sign_type = sign_type
        self.charset = charset

    def _format_private_key(self, key):
        key = key.strip()
        if '-----BEGIN' not in key:
            key = '-----BEGIN PRIVATE KEY-----\n' + key + '\n-----END PRIVATE KEY-----'
        return key

    def _format_public_key(self, key):
        key = key.strip()
        if '-----BEGIN' not in key:
            key = '-----BEGIN PUBLIC KEY-----\n' + key + '\n-----END PUBLIC KEY-----'
        return key

    def _sign(self, params):
        sorted_params = sorted(params.items())
        sign_str = '&amp;'.join([f'{k}={v}' for k, v in sorted_params if v])
        
        private_key = serialization.load_pem_private_key(
            self.private_key.encode('utf-8'),
            password=None,
            backend=default_backend()
        )
        
        if self.sign_type == 'RSA2':
            signature = private_key.sign(
                sign_str.encode('utf-8'),
                padding.PKCS1v15(),
                hashes.SHA256()
            )
        else:
            signature = private_key.sign(
                sign_str.encode('utf-8'),
                padding.PKCS1v15(),
                hashes.SHA1()
            )
        
        return base64.b64encode(signature).decode('utf-8')

    def _verify(self, params, signature):
        sorted_params = sorted(params.items())
        sign_str = '&amp;'.join([f'{k}={v}' for k, v in sorted_params if k != 'sign' and k != 'sign_type' and v])
        
        public_key = serialization.load_pem_public_key(
            self.public_key.encode('utf-8'),
            backend=default_backend()
        )
        
        try:
            if self.sign_type == 'RSA2':
                public_key.verify(
                    base64.b64decode(signature),
                    sign_str.encode('utf-8'),
                    padding.PKCS1v15(),
                    hashes.SHA256()
                )
            else:
                public_key.verify(
                    base64.b64decode(signature),
                    sign_str.encode('utf-8'),
                    padding.PKCS1v15(),
                    hashes.SHA1()
                )
            return True
        except:
            return False

    def _build_request_params(self, method, biz_content, **kwargs):
        params = {
            'app_id': self.app_id,
            'method': method,
            'format': 'JSON',
            'charset': self.charset,
            'sign_type': self.sign_type,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'version': '1.0',
            'biz_content': json.dumps(biz_content, separators=(',', ':'))
        }
        
        if self.notify_url:
            params['notify_url'] = self.notify_url
        if self.return_url:
            params['return_url'] = self.return_url
            
        params.update(kwargs)
        
        params['sign'] = self._sign(params)
        return params

    def page_pay(self, subject, out_trade_no, total_amount, return_url=None, notify_url=None, **kwargs):
        biz_content = {
            'subject': subject,
            'out_trade_no': out_trade_no,
            'total_amount': str(total_amount),
            'product_code': 'FAST_INSTANT_TRADE_PAY'
        }
        biz_content.update(kwargs)
        
        params = self._build_request_params('alipay.trade.page.pay', biz_content)
        if return_url:
            params['return_url'] = return_url
        if notify_url:
            params['notify_url'] = notify_url
            
        query_string = '&amp;'.join([f'{k}={quote_plus(str(v))}' for k, v in params.items()])
        return f'{self.gateway}?{query_string}'

    def wap_pay(self, subject, out_trade_no, total_amount, return_url=None, notify_url=None, **kwargs):
        biz_content = {
            'subject': subject,
            'out_trade_no': out_trade_no,
            'total_amount': str(total_amount),
            'product_code': 'QUICK_WAP_WAY'
        }
        biz_content.update(kwargs)
        
        params = self._build_request_params('alipay.trade.wap.pay', biz_content)
        if return_url:
            params['return_url'] = return_url
        if notify_url:
            params['notify_url'] = notify_url
            
        query_string = '&amp;'.join([f'{k}={quote_plus(str(v))}' for k, v in params.items()])
        return f'{self.gateway}?{query_string}'

    def query(self, out_trade_no=None, trade_no=None):
        biz_content = {}
        if out_trade_no:
            biz_content['out_trade_no'] = out_trade_no
        if trade_no:
            biz_content['trade_no'] = trade_no
            
        params = self._build_request_params('alipay.trade.query', biz_content)
        
        response = requests.get(self.gateway, params=params)
        result = response.json()
        
        return result

    def verify_notify(self, data):
        if isinstance(data, str):
            from urllib.parse import parse_qs
            data = parse_qs(data)
            data = {k: v[0] for k, v in data.items()}
        
        signature = data.get('sign')
        if not signature:
            return False
        
        return self._verify(data, signature)

