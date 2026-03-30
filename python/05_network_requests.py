# ============================================================
# Python网络请求 - SRE必备技能
# ============================================================
# 学习目标: 掌握HTTP请求、API调用、健康检查、Webhook通知
# 运行方式: python 05_network_requests.py
# 依赖: pip install requests
# 适用场景: 服务监控、API调用、告警通知、数据采集
# ============================================================

# 导入必要的模块
import socket  # 用于网络基础操作
import json    # 用于处理JSON数据
from datetime import datetime  # 用于时间戳和响应时间计算
from urllib.parse import urlparse, urljoin  # 用于URL解析和构建

print("=" * 60)
print("Python网络请求 - SRE必备技能")
print("=" * 60)

# 检查requests库是否安装
try:
    import requests  # 用于HTTP请求
    from requests.exceptions import RequestException, Timeout, ConnectionError  # 导入异常类
    HAS_REQUESTS = True
    print("✓ requests已安装")
except ImportError:
    HAS_REQUESTS = False
    print("✗ requests未安装,请执行: pip install requests")

# ==================== 1. Socket基础 ====================
print("\n【1. Socket基础操作】")


def get_local_ip():
    """获取本机IP地址
    
    返回值:
        str: 本机的IP地址，失败时返回127.0.0.1
    """
    try:
        # 创建一个UDP socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # 连接到Google的DNS服务器
        s.connect(("8.8.8.8", 80))
        # 获取本地套接字的地址
        ip = s.getsockname()[0]
        # 关闭socket
        s.close()
        return ip
    except:
        # 出错时返回localhost
        return "127.0.0.1"


def resolve_dns(domain):
    """DNS解析 - 将域名转换为IP地址
    
    参数:
        domain (str): 要解析的域名
    
    返回值:
        str: 解析后的IP地址，失败时返回None
    """
    try:
        # 使用gethostbyname函数解析域名
        return socket.gethostbyname(domain)
    except socket.gaierror:
        # 解析失败时返回None
        return None


def check_port(host, port, timeout=2):
    """检测端口是否开放
    
    参数:
        host (str): 主机名或IP地址
        port (int): 端口号
        timeout (int): 超时时间（秒）
    
    返回值:
        bool: 端口开放返回True，否则返回False
    """
    try:
        # 创建一个TCP socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 设置超时时间
        sock.settimeout(timeout)
        # 尝试连接，返回0表示成功
        result = sock.connect_ex((host, port))
        # 关闭socket
        sock.close()
        # 返回连接结果
        return result == 0
    except:
        # 出错时返回False
        return False

# 调用示例
print(f"本机IP: {get_local_ip()}")
print(f"DNS解析 baidu.com: {resolve_dns('baidu.com')}")
print(f"端口检测 localhost:80: {'开放' if check_port('localhost', 80) else '关闭'}")

# ==================== 2. HTTP基础请求 ====================
print("\n【2. HTTP基础请求】")

if HAS_REQUESTS:
    def http_get_demo():
        """GET请求示例 - 用于获取数据"""
        print("GET请求示例:")
        try:
            # 发送GET请求，带参数
            response = requests.get(
                'https://httpbin.org/get',  # 请求URL
                params={'key': 'value', 'page': 1},  # 查询参数
                timeout=10  # 超时设置
            )
            # 打印响应信息
            print(f"状态码: {response.status_code}")  # HTTP状态码
            print(f"响应时间: {response.elapsed.total_seconds():.3f}秒")  # 响应时间
            print(f"Content-Type: {response.headers.get('Content-Type')}")  # 内容类型
            
            # 解析JSON响应
            data = response.json()
            print(f"请求参数: {data.get('args', {})}")  # 打印请求参数
        except RequestException as e:
            # 处理请求异常
            print(f"请求失败: {e}")
    
    def http_post_demo():
        """POST请求示例 - 用于提交数据"""
        print("\nPOST请求示例:")
        try:
            # 准备要发送的数据
            data = {'username': 'admin', 'password': 'secret'}
            # 发送POST请求，JSON格式数据
            response = requests.post(
                'https://httpbin.org/post',  # 请求URL
                json=data,  # JSON格式数据
                timeout=10  # 超时设置
            )
            # 打印响应信息
            print(f"状态码: {response.status_code}")  # HTTP状态码
            # 解析JSON响应
            result = response.json()
            print(f"请求数据: {result.get('json', {})}")  # 打印发送的数据
        except RequestException as e:
            # 处理请求异常
            print(f"请求失败: {e}")
    
    # 调用示例
    http_get_demo()
    http_post_demo()

# ==================== 3. 请求头和认证 ====================
print("\n【3. 请求头和认证】")

if HAS_REQUESTS:
    def request_with_headers():
        """带请求头的请求 - 用于传递额外信息"""
        # 定义请求头
        headers = {
            'User-Agent': 'SRE-Monitor/1.0',  # 标识客户端
            'Accept': 'application/json',  # 接受JSON格式
            'X-Custom-Header': 'custom-value'  # 自定义头
        }
        
        try:
            # 发送带请求头的GET请求
            response = requests.get(
                'https://httpbin.org/headers',  # 专门用于测试请求头的服务
                headers=headers,  # 传递请求头
                timeout=10  # 超时设置
            )
            print(f"请求头已发送: {response.status_code}")  # 打印状态码
        except RequestException as e:
            # 处理请求异常
            print(f"请求失败: {e}")
    
    def request_with_auth():
        """带认证的请求 - 用于需要身份验证的API"""
        print("\n认证方式示例:")
        
        # 基本认证示例
        print("  Basic Auth: requests.get(url, auth=('user', 'pass'))")
        # Bearer Token认证示例
        print("  Bearer Token: headers={'Authorization': 'Bearer token'}")
        # API Key认证示例
        print("  API Key: headers={'X-API-Key': 'your-key'}")
    
    # 调用示例
    request_with_headers()
    request_with_auth()

# ==================== 4. API客户端封装 ====================
print("\n【4. API客户端封装】")

if HAS_REQUESTS:
    class APIClient:
        """API客户端 - 封装HTTP请求，方便复用"""
        
        def __init__(self, base_url, timeout=10, retries=3):
            """初始化API客户端
            
            参数:
                base_url (str): API基础URL
                timeout (int): 超时时间（秒）
                retries (int): 重试次数
            """
            # 移除URL末尾的斜杠
            self.base_url = base_url.rstrip('/')
            # 设置超时时间
            self.timeout = timeout
            # 设置重试次数
            self.retries = retries
            # 创建Session对象（可复用连接）
            self.session = requests.Session()
            # 设置默认请求头
            self.session.headers.update({
                'User-Agent': 'SRE-APIClient/1.0',
                'Accept': 'application/json'
            })
        
        def set_auth_token(self, token):
            """设置认证Token
            
            参数:
                token (str): 认证Token
            """
            # 设置Bearer Token
            self.session.headers['Authorization'] = f'Bearer {token}'
        
        def set_headers(self, headers):
            """设置请求头
            
            参数:
                headers (dict): 请求头字典
            """
            # 更新请求头
            self.session.headers.update(headers)
        
        def _request(self, method, endpoint, **kwargs):
            """发送请求（内部方法）
            
            参数:
                method (str): HTTP方法（GET, POST, PUT, DELETE等）
                endpoint (str): API端点
                **kwargs: 其他参数
            
            返回值:
                dict: 请求结果
            """
            # 构建完整URL
            url = f"{self.base_url}{endpoint}"
            # 设置默认超时
            kwargs.setdefault('timeout', self.timeout)
            
            # 重试机制
            for attempt in range(self.retries):
                try:
                    # 发送请求
                    response = self.session.request(method, url, **kwargs)
                    # 返回结果
                    return {
                        'success': True,
                        'status_code': response.status_code,
                        'data': response.json() if response.content else None,
                        'elapsed': response.elapsed.total_seconds()
                    }
                except Timeout:
                    # 超时异常
                    if attempt == self.retries - 1:
                        return {'success': False, 'error': 'timeout'}
                except ConnectionError:
                    # 连接异常
                    if attempt == self.retries - 1:
                        return {'success': False, 'error': 'connection_failed'}
                except Exception as e:
                    # 其他异常
                    return {'success': False, 'error': str(e)}
            
            # 达到最大重试次数
            return {'success': False, 'error': 'max_retries_exceeded'}
        
        def get(self, endpoint, params=None):
            """GET请求
            
            参数:
                endpoint (str): API端点
                params (dict): 查询参数
            
            返回值:
                dict: 请求结果
            """
            return self._request('GET', endpoint, params=params)
        
        def post(self, endpoint, data=None):
            """POST请求
            
            参数:
                endpoint (str): API端点
                data (dict): 请求数据
            
            返回值:
                dict: 请求结果
            """
            return self._request('POST', endpoint, json=data)
        
        def put(self, endpoint, data=None):
            """PUT请求
            
            参数:
                endpoint (str): API端点
                data (dict): 请求数据
            
            返回值:
                dict: 请求结果
            """
            return self._request('PUT', endpoint, json=data)
        
        def delete(self, endpoint):
            """DELETE请求
            
            参数:
                endpoint (str): API端点
            
            返回值:
                dict: 请求结果
            """
            return self._request('DELETE', endpoint)
        
        def health_check(self, endpoint='/health'):
            """健康检查
            
            参数:
                endpoint (str): 健康检查端点
            
            返回值:
                bool: 服务健康返回True，否则返回False
            """
            result = self.get(endpoint)
            return result.get('success', False) and result.get('status_code') == 200
    
    # 使用示例
    client = APIClient('https://httpbin.org')
    result = client.get('/get', params={'test': 'value'})
    print(f"API调用结果: 状态码={result.get('status_code')}, 耗时={result.get('elapsed', 0):.3f}秒")

# ==================== 5. 健康检查 ====================
print("\n【5. 服务健康检查】")

if HAS_REQUESTS:
    def check_http_service(url, timeout=10, expected_status=200):
        """检查HTTP服务健康状态
        
        参数:
            url (str): 服务URL
            timeout (int): 超时时间（秒）
            expected_status (int): 期望的HTTP状态码
        
        返回值:
            dict: 检查结果
        """
        # 初始化结果字典
        result = {
            'url': url,
            'status': 'unknown',  # 状态：unknown, healthy, unhealthy, timeout, connection_error, error
            'status_code': None,  # HTTP状态码
            'response_time': None,  # 响应时间
            'error': None  # 错误信息
        }
        
        try:
            # 记录开始时间
            start = datetime.now()
            # 发送GET请求，允许重定向
            response = requests.get(url, timeout=timeout, allow_redirects=True)
            # 计算响应时间
            elapsed = (datetime.now() - start).total_seconds()
            
            # 更新结果
            result['status_code'] = response.status_code
            result['response_time'] = elapsed
            
            # 根据状态码判断健康状态
            if response.status_code == expected_status:
                result['status'] = 'healthy'
            else:
                result['status'] = 'unhealthy'
                
        except Timeout:
            # 处理超时
            result['status'] = 'timeout'
            result['error'] = '请求超时'
        except ConnectionError:
            # 处理连接失败
            result['status'] = 'connection_error'
            result['error'] = '连接失败'
        except Exception as e:
            # 处理其他异常
            result['status'] = 'error'
            result['error'] = str(e)
        
        return result
    
    def check_tcp_service(host, port, timeout=5):
        """检查TCP服务健康状态
        
        参数:
            host (str): 主机名或IP地址
            port (int): 端口号
            timeout (int): 超时时间（秒）
        
        返回值:
            bool: 服务健康返回True，否则返回False
        """
        # 调用之前定义的check_port函数
        return check_port(host, port, timeout)
    
    def check_services(services):
        """批量检查服务健康状态
        
        参数:
            services (list): 服务列表，每个服务包含name、type和相关参数
        
        返回值:
            list: 检查结果列表
        """
        results = []
        # 遍历服务列表
        for service in services:
            if service.get('type') == 'http':
                # 检查HTTP服务
                result = check_http_service(service['url'])
            elif service.get('type') == 'tcp':
                # 检查TCP服务
                result = {
                    'host': service['host'],
                    'port': service['port'],
                    'status': 'healthy' if check_tcp_service(service['host'], service['port']) else 'unhealthy'
                }
            # 添加服务名称
            result['name'] = service['name']
            results.append(result)
        return results
    
    # 定义要检查的服务
    services = [
        {'name': '百度', 'type': 'http', 'url': 'https://www.baidu.com'},
        {'name': '本地HTTP', 'type': 'tcp', 'host': 'localhost', 'port': 80},
    ]
    
    # 执行健康检查并打印结果
    print("服务健康检查:")
    for svc in check_services(services):
        if 'url' in svc:
            # HTTP服务结果
            print(f"  {svc['name']}: {svc['status']} ({svc.get('response_time', 0):.3f}s)")
        else:
            # TCP服务结果
            print(f"  {svc['name']}: {svc['status']}")

# ==================== 6. Webhook通知 ====================
print("\n【6. Webhook通知】")

if HAS_REQUESTS:
    class WebhookNotifier:
        """Webhook通知器 - 用于发送各种平台的通知"""
        
        def __init__(self):
            """初始化通知器"""
            # 创建Session对象
            self.session = requests.Session()
        
        def send_dingtalk(self, webhook_url, content, at_mobiles=None, at_all=False):
            """发送钉钉通知
            
            参数:
                webhook_url (str): 钉钉机器人Webhook URL
                content (str): 通知内容
                at_mobiles (list): 要@的手机号列表
                at_all (bool): 是否@所有人
            
            返回值:
                bool: 发送成功返回True，否则返回False
            """
            # 构建请求数据
            data = {
                "msgtype": "text",  # 消息类型为文本
                "text": {"content": content},  # 消息内容
                "at": {
                    "atMobiles": at_mobiles or [],  # @的手机号
                    "isAtAll": at_all  # 是否@所有人
                }
            }
            
            try:
                # 发送POST请求
                response = self.session.post(webhook_url, json=data, timeout=10)
                # 返回发送结果
                return response.status_code == 200
            except Exception as e:
                # 处理异常
                print(f"钉钉通知失败: {e}")
                return False
        
        def send_wechat(self, webhook_url, content):
            """发送企业微信通知
            
            参数:
                webhook_url (str): 企业微信机器人Webhook URL
                content (str): 通知内容
            
            返回值:
                bool: 发送成功返回True，否则返回False
            """
            # 构建请求数据
            data = {
                "msgtype": "text",  # 消息类型为文本
                "text": {"content": content}  # 消息内容
            }
            
            try:
                # 发送POST请求
                response = self.session.post(webhook_url, json=data, timeout=10)
                # 返回发送结果
                return response.status_code == 200
            except Exception as e:
                # 处理异常
                print(f"企业微信通知失败: {e}")
                return False
        
        def send_slack(self, webhook_url, text, username="SRE Bot"):
            """发送Slack通知
            
            参数:
                webhook_url (str): Slack Webhook URL
                text (str): 通知内容
                username (str): 机器人用户名
            
            返回值:
                bool: 发送成功返回True，否则返回False
            """
            # 构建请求数据
            data = {
                "text": text,  # 消息内容
                "username": username  # 机器人用户名
            }
            
            try:
                # 发送POST请求
                response = self.session.post(webhook_url, json=data, timeout=10)
                # 返回发送结果
                return response.status_code == 200
            except Exception as e:
                # 处理异常
                print(f"Slack通知失败: {e}")
                return False
        
        def send_custom(self, webhook_url, data):
            """发送自定义Webhook
            
            参数:
                webhook_url (str): Webhook URL
                data (dict): 自定义数据
            
            返回值:
                bool: 发送成功返回True，否则返回False
            """
            try:
                # 发送POST请求
                response = self.session.post(webhook_url, json=data, timeout=10)
                # 返回发送结果
                return response.status_code == 200
            except Exception as e:
                # 处理异常
                print(f"Webhook通知失败: {e}")
                return False
    
    # 使用示例
    print("""
Webhook使用示例:

notifier = WebhookNotifier()

# 钉钉机器人
notifier.send_dingtalk(
    "https://oapi.dingtalk.com/robot/send?access_token=xxx",
    "【告警】服务器CPU使用率超过90%"
)

# 企业微信机器人
notifier.send_wechat(
    "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx",
    "【告警】服务器CPU使用率超过90%"
)
""")

# ==================== 7. 下载文件 ====================
print("\n【7. 下载文件】")

if HAS_REQUESTS:
    def download_file(url, save_path, chunk_size=8192):
        """下载文件
        
        参数:
            url (str): 文件URL
            save_path (str): 保存路径
            chunk_size (int): 分块大小（字节）
        
        返回值:
            bool: 下载成功返回True，否则返回False
        """
        try:
            # 发送GET请求，开启流式下载
            response = requests.get(url, stream=True, timeout=30)
            # 检查HTTP状态码
            response.raise_for_status()
            
            # 获取文件大小
            total_size = int(response.headers.get('content-length', 0))
            
            # 写入文件
            with open(save_path, 'wb') as f:
                downloaded = 0
                # 分块读取并写入
                for chunk in response.iter_content(chunk_size=chunk_size):
                    if chunk:  # 过滤空块
                        f.write(chunk)
                        downloaded += len(chunk)
                        # 计算下载进度（注释掉的代码）
                        # if total_size:
                        #     percent = (downloaded / total_size) * 100
            
            print(f"✓ 下载完成: {save_path}")
            return True
            
        except Exception as e:
            print(f"✗ 下载失败: {e}")
            return False
    
    # 使用示例
    print("下载文件示例:")
    print("  download_file('https://example.com/file.zip', 'file.zip')")

# ==================== 8. Prometheus接口 ====================
print("\n【8. Prometheus接口调用】")

if HAS_REQUESTS:
    class PrometheusClient:
        """Prometheus客户端 - 用于查询监控数据"""
        
        def __init__(self, base_url):
            """初始化Prometheus客户端
            
            参数:
                base_url (str): Prometheus服务器URL
            """
            # 移除URL末尾的斜杠
            self.base_url = base_url.rstrip('/')
        
        def query(self, query, time=None):
            """即时查询 - 获取指定时间点的监控数据
            
            参数:
                query (str): PromQL查询语句
                time (str): 查询时间（可选）
            
            返回值:
                dict: 查询结果
            """
            # 构建查询参数
            params = {'query': query}
            if time:
                params['time'] = time
            
            try:
                # 发送GET请求
                response = requests.get(
                    f"{self.base_url}/api/v1/query",  # Prometheus API端点
                    params=params,  # 查询参数
                    timeout=10  # 超时设置
                )
                # 返回JSON结果
                return response.json()
            except Exception as e:
                # 处理异常
                return {'status': 'error', 'error': str(e)}
        
        def query_range(self, query, start, end, step):
            """范围查询 - 获取时间范围内的监控数据
            
            参数:
                query (str): PromQL查询语句
                start (str): 开始时间
                end (str): 结束时间
                step (str): 时间步长
            
            返回值:
                dict: 查询结果
            """
            # 构建查询参数
            params = {
                'query': query,  # 查询语句
                'start': start,  # 开始时间
                'end': end,  # 结束时间
                'step': step  # 时间步长
            }
            
            try:
                # 发送GET请求
                response = requests.get(
                    f"{self.base_url}/api/v1/query_range",  # Prometheus API端点
                    params=params,  # 查询参数
                    timeout=30  # 超时设置
                )
                # 返回JSON结果
                return response.json()
            except Exception as e:
                # 处理异常
                return {'status': 'error', 'error': str(e)}
    
    # 使用示例
    print("""
Prometheus查询示例:

prom = PrometheusClient('http://prometheus:9090')

# 查询CPU使用率
result = prom.query('100 - (avg by(instance) (irate(node_cpu_seconds_total{mode="idle"}[5m])) * 100)')

# 范围查询
result = prom.query_range(
    'node_memory_MemAvailable_bytes',
    start='2024-01-01T00:00:00Z',
    end='2024-01-01T01:00:00Z',
    step='15s'
)
""")

# ==================== 9. 实用工具函数 ====================
print("\n【9. 实用工具函数】")

def is_valid_url(url):
    """验证URL格式是否有效
    
    参数:
        url (str): 要验证的URL
    
    返回值:
        bool: URL有效返回True，否则返回False
    """
    try:
        # 解析URL
        result = urlparse(url)
        # 检查是否包含scheme和netloc
        return all([result.scheme, result.netloc])
    except:
        # 解析失败返回False
        return False

def parse_url(url):
    """解析URL，提取各个部分
    
    参数:
        url (str): 要解析的URL
    
    返回值:
        dict: 包含URL各个部分的字典
    """
    # 解析URL
    parsed = urlparse(url)
    # 返回解析结果
    return {
        'scheme': parsed.scheme,  # 协议（http/https）
        'host': parsed.hostname,  # 主机名
        'port': parsed.port,  # 端口
        'path': parsed.path,  # 路径
        'query': parsed.query  # 查询参数
    }

def build_url(base, path, params=None):
    """构建URL
    
    参数:
        base (str): 基础URL
        path (str): 路径
        params (dict): 查询参数
    
    返回值:
        str: 构建好的完整URL
    """
    # 拼接基础URL和路径
    url = urljoin(base, path)
    # 添加查询参数
    if params:
        # 构建查询字符串
        query = '&'.join(f"{k}={v}" for k, v in params.items())
        # 拼接完整URL
        url = f"{url}?{query}"
    return url

# 调用示例
print(f"URL验证: {is_valid_url('https://example.com/path')}")
print(f"URL解析: {parse_url('https://example.com:8080/api/users?id=1')}")
print(f"URL构建: {build_url('https://api.example.com', '/users', {'page': 1})}")

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. requests是Python最常用的HTTP库 - 用于发送各种HTTP请求
2. 使用Session复用连接,提高性能 - 减少网络开销
3. 设置timeout避免请求卡死 - 防止脚本因为网络问题挂起
4. 异常处理保证脚本健壮性 - 即使遇到错误也能正常运行
5. 封装API客户端便于复用 - 减少重复代码，提高可维护性
6. Webhook实现告警通知 - 及时了解系统状态

SRE常用场景:
- 服务健康检查 - 确保服务正常运行
- API接口调用 - 与其他系统交互
- 监控数据采集 - 收集系统指标
- 告警通知发送 - 及时响应异常
- 配置中心交互 - 管理配置信息

练习建议:
- 写一个服务健康检查脚本 - 定期检查服务状态
- 实现钉钉/企业微信告警通知 - 当服务异常时及时通知
- 封装一个通用的API客户端类 - 便于与各种API交互
""")
