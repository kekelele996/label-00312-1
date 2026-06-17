"""
IP 地址获取工具
"""


def get_client_ip(request):
    """
    从请求中获取客户端真实 IP 地址
    支持代理服务器和 CDN 场景
    """
    # 常见的代理头，按优先级排序
    ip_headers = [
        'HTTP_X_FORWARDED_FOR',
        'HTTP_X_REAL_IP',
        'HTTP_CF_CONNECTING_IP',  # Cloudflare
        'HTTP_TRUE_CLIENT_IP',    # Akamai
        'HTTP_X_CLIENT_IP',
        'REMOTE_ADDR',
    ]
    
    for header in ip_headers:
        ip = request.META.get(header)
        if ip:
            # X-Forwarded-For 可能包含多个 IP，取第一个（客户端真实 IP）
            if ',' in ip:
                ip = ip.split(',')[0].strip()
            # 验证 IP 格式
            if is_valid_ip(ip):
                return ip
    
    return None


def is_valid_ip(ip):
    """
    验证 IP 地址格式（支持 IPv4 和 IPv6）
    """
    import re
    
    # IPv4 格式
    ipv4_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if re.match(ipv4_pattern, ip):
        parts = ip.split('.')
        return all(0 <= int(part) <= 255 for part in parts)
    
    # IPv6 格式（简化验证）
    ipv6_pattern = r'^([0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}$'
    if re.match(ipv6_pattern, ip):
        return True
    
    # IPv6 缩写格式
    if '::' in ip:
        return True
    
    return False
