"""
收钱吧支付工具 - 支持个人商户的微信/支付宝支付
官方文档: https://www.shouqianba.com/doc/
"""
import os
import json
import time
import hashlib
import hmac
import base64
import uuid
import requests
from typing import Dict, Any, Optional
from urllib.parse import urlencode


class ShouqianbaPayment:
    """收钱吧支付客户端"""
    
    def __init__(self):
        """初始化收钱吧支付客户端"""
        # 从环境变量读取配置
        self.merchant_id = os.getenv("SHOUQIANBA_MERCHANT_ID", "")
        self.app_id = os.getenv("SHOUQIANBA_APP_ID", "")
        self.app_secret = os.getenv("SHOUQIANBA_APP_SECRET", "")
        self.terminal_sn = os.getenv("SHOUQIANBA_TERMINAL_SN", "")
        self.terminal_key = os.getenv("SHOUQIANBA_TERMINAL_KEY", "")
        self.callback_url = os.getenv("PAYMENT_CALLBACK_URL", "")
        
        # 收钱吧API地址
        self.api_url = "https://api.shouqianba.com"
        
        # 检查配置
        self._check_config()
    
    def _check_config(self) -> bool:
        """检查配置是否完整"""
        if not self.app_id or not self.app_secret:
            self._configured = False
            return False
        self._configured = True
        return True
    
    def is_configured(self) -> bool:
        """检查是否已配置"""
        return self._configured
    
    def _generate_sign(self, params: Dict[str, Any]) -> str:
        """
        生成签名
        
        Args:
            params: 请求参数
        
        Returns:
            签名字符串
        """
        # 按字典序排序
        sorted_params = sorted(params.items(), key=lambda x: x[0])
        # 拼接字符串
        sign_str = "&".join([f"{k}={v}" for k, v in sorted_params if v])
        # HMAC-SHA256签名
        sign = hmac.new(
            self.app_secret.encode('utf-8'),
            sign_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return sign.upper()
    
    def _generate_order_id(self) -> str:
        """生成订单号"""
        return f"TL{int(time.time())}{uuid.uuid4().hex[:8].upper()}"
    
    def create_order(
        self,
        amount: float,
        title: str,
        order_id: Optional[str] = None,
        pay_type: str = "wechat",  # wechat 或 alipay
        description: str = ""
    ) -> Dict[str, Any]:
        """
        创建支付订单
        
        Args:
            amount: 支付金额（元）
            title: 商品标题
            order_id: 订单号（可选，自动生成）
            pay_type: 支付方式 wechat/alipay
            description: 商品描述
        
        Returns:
            订单信息，包含支付链接、二维码等
        """
        if not self._configured:
            return {
                "success": False,
                "error": "收钱吧未配置，请在 .env 文件中填写 SHOUQIANBA_APP_ID 和 SHOUQIANBA_APP_SECRET",
                "demo_mode": True,
                "order_id": self._generate_order_id(),
                "amount": amount,
                "title": title
            }
        
        # 生成订单号
        if not order_id:
            order_id = self._generate_order_id()
        
        # 支付金额转换为分
        amount_fen = int(amount * 100)
        
        # 构建请求参数
        params = {
            "app_id": self.app_id,
            "merchant_id": self.merchant_id,
            "order_id": order_id,
            "total_amount": amount_fen,
            "subject": title,
            "body": description or title,
            "notify_url": self.callback_url,
            "timestamp": int(time.time()),
            "nonce_str": uuid.uuid4().hex
        }
        
        # 根据支付方式设置不同的参数
        if pay_type == "wechat":
            params["pay_way"] = "WECHAT"
        else:
            params["pay_way"] = "ALIPAY"
        
        # 生成签名
        params["sign"] = self._generate_sign(params)
        
        try:
            # 调用收钱吧API
            response = requests.post(
                f"{self.api_url}/v1/pay/create",
                json=params,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            result = response.json()
            
            if result.get("code") == "SUCCESS":
                return {
                    "success": True,
                    "order_id": order_id,
                    "amount": amount,
                    "title": title,
                    "pay_type": pay_type,
                    "qr_code": result.get("qr_code", ""),
                    "pay_url": result.get("pay_url", ""),
                    "deep_link": result.get("deep_link", ""),  # 小程序跳转链接
                    "expire_time": result.get("expire_time", "")
                }
            else:
                return {
                    "success": False,
                    "error": result.get("message", "创建订单失败"),
                    "order_id": order_id
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"支付请求失败: {str(e)}",
                "order_id": order_id
            }
    
    def query_order(self, order_id: str) -> Dict[str, Any]:
        """
        查询订单状态
        
        Args:
            order_id: 订单号
        
        Returns:
            订单状态信息
        """
        if not self._configured:
            return {
                "success": False,
                "error": "收钱吧未配置",
                "demo_mode": True,
                "order_id": order_id,
                "status": "pending"
            }
        
        params = {
            "app_id": self.app_id,
            "order_id": order_id,
            "timestamp": int(time.time()),
            "nonce_str": uuid.uuid4().hex
        }
        
        params["sign"] = self._generate_sign(params)
        
        try:
            response = requests.post(
                f"{self.api_url}/v1/pay/query",
                json=params,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            result = response.json()
            
            if result.get("code") == "SUCCESS":
                return {
                    "success": True,
                    "order_id": order_id,
                    "status": result.get("trade_state", "UNKNOWN"),
                    "amount": result.get("total_amount", 0) / 100,
                    "pay_time": result.get("pay_time", "")
                }
            else:
                return {
                    "success": False,
                    "error": result.get("message", "查询失败"),
                    "order_id": order_id
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"查询失败: {str(e)}",
                "order_id": order_id
            }
    
    def refund_order(
        self,
        order_id: str,
        refund_amount: float,
        refund_reason: str = "用户申请退款"
    ) -> Dict[str, Any]:
        """
        订单退款
        
        Args:
            order_id: 原订单号
            refund_amount: 退款金额
            refund_reason: 退款原因
        
        Returns:
            退款结果
        """
        if not self._configured:
            return {
                "success": False,
                "error": "收钱吧未配置",
                "demo_mode": True,
                "order_id": order_id,
                "refund_amount": refund_amount
            }
        
        refund_id = f"RF{int(time.time())}{uuid.uuid4().hex[:8].upper()}"
        
        params = {
            "app_id": self.app_id,
            "order_id": order_id,
            "refund_id": refund_id,
            "refund_amount": int(refund_amount * 100),
            "refund_reason": refund_reason,
            "timestamp": int(time.time()),
            "nonce_str": uuid.uuid4().hex
        }
        
        params["sign"] = self._generate_sign(params)
        
        try:
            response = requests.post(
                f"{self.api_url}/v1/pay/refund",
                json=params,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            result = response.json()
            
            if result.get("code") == "SUCCESS":
                return {
                    "success": True,
                    "order_id": order_id,
                    "refund_id": refund_id,
                    "refund_amount": refund_amount,
                    "status": "refunded"
                }
            else:
                return {
                    "success": False,
                    "error": result.get("message", "退款失败"),
                    "order_id": order_id
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"退款失败: {str(e)}",
                "order_id": order_id
            }


# 创建全局实例
shouqianba_client = ShouqianbaPayment()


def create_payment_order(
    amount: float,
    title: str,
    order_id: Optional[str] = None,
    pay_type: str = "wechat",
    description: str = ""
) -> Dict[str, Any]:
    """
    创建支付订单（简化接口）
    
    Args:
        amount: 金额（元）
        title: 商品标题
        order_id: 订单号
        pay_type: wechat/alipay
        description: 描述
    
    Returns:
        订单信息
    """
    return shouqianba_client.create_order(
        amount=amount,
        title=title,
        order_id=order_id,
        pay_type=pay_type,
        description=description
    )


def query_payment_order(order_id: str) -> Dict[str, Any]:
    """查询订单状态"""
    return shouqianba_client.query_order(order_id)


def refund_payment_order(
    order_id: str,
    refund_amount: float,
    refund_reason: str = "用户申请退款"
) -> Dict[str, Any]:
    """订单退款"""
    return shouqianba_client.refund_order(
        order_id=order_id,
        refund_amount=refund_amount,
        refund_reason=refund_reason
    )
