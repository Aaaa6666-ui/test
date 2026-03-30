# ============================================================
# Python API开发 - SRE平台开发技能
# ============================================================
# 学习目标: 掌握Flask基础、RESTful API、接口认证
# 运行方式: python 08_api_development.py
# 依赖: pip install flask
# ============================================================

import json
import time
import hashlib
import secrets
from datetime import datetime, timedelta
from functools import wraps

print("=" * 60)
print("Python API开发 - SRE平台开发技能")
print("=" * 60)

try:
    from flask import Flask, request, jsonify, g
    HAS_FLASK = True
    print("✓ Flask已安装")
except ImportError:
    HAS_FLASK = False
    print("✗ Flask未安装,请执行: pip install flask")

# ==================== 1. Flask基础 ====================
print("\n【1. Flask基础结构】")

if HAS_FLASK:
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    
    @app.route('/')
    def index():
        return jsonify({'message': 'SRE运维平台API', 'version': '1.0.0'})
    
    @app.route('/health')
    def health():
        return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})
    
    print("Flask路由示例:")
    print("  GET /           - 首页")
    print("  GET /health     - 健康检查")

# ==================== 2. RESTful API设计 ====================
print("\n【2. RESTful API设计】")

if HAS_FLASK:
    servers_data = [
        {'id': 1, 'name': 'web-01', 'ip': '192.168.1.10', 'status': 'running'},
        {'id': 2, 'name': 'web-02', 'ip': '192.168.1.11', 'status': 'running'},
        {'id': 3, 'name': 'db-01', 'ip': '192.168.1.20', 'status': 'stopped'},
    ]
    
    @app.route('/api/v1/servers', methods=['GET'])
    def get_servers():
        return jsonify({'servers': servers_data, 'total': len(servers_data)})
    
    @app.route('/api/v1/servers/<int:server_id>', methods=['GET'])
    def get_server(server_id):
        server = next((s for s in servers_data if s['id'] == server_id), None)
        if server:
            return jsonify(server)
        return jsonify({'error': 'Server not found'}), 404
    
    @app.route('/api/v1/servers', methods=['POST'])
    def create_server():
        data = request.get_json()
        new_server = {
            'id': len(servers_data) + 1,
            'name': data.get('name'),
            'ip': data.get('ip'),
            'status': 'unknown'
        }
        servers_data.append(new_server)
        return jsonify(new_server), 201
    
    @app.route('/api/v1/servers/<int:server_id>', methods=['PUT'])
    def update_server(server_id):
        server = next((s for s in servers_data if s['id'] == server_id), None)
        if not server:
            return jsonify({'error': 'Server not found'}), 404
        
        data = request.get_json()
        server.update(data)
        return jsonify(server)
    
    @app.route('/api/v1/servers/<int:server_id>', methods=['DELETE'])
    def delete_server(server_id):
        global servers_data
        servers_data = [s for s in servers_data if s['id'] != server_id]
        return jsonify({'message': 'Server deleted'}), 204
    
    print("RESTful API示例:")
    print("  GET    /api/v1/servers      - 获取服务器列表")
    print("  GET    /api/v1/servers/:id  - 获取单个服务器")
    print("  POST   /api/v1/servers      - 创建服务器")
    print("  PUT    /api/v1/servers/:id  - 更新服务器")
    print("  DELETE /api/v1/servers/:id  - 删除服务器")

# ==================== 3. 请求参数处理 ====================
print("\n【3. 请求参数处理】")

if HAS_FLASK:
    @app.route('/api/v1/query', methods=['GET'])
    def handle_query():
        name = request.args.get('name', '')
        page = request.args.get('page', 1, type=int)
        size = request.args.get('size', 10, type=int)
        
        return jsonify({
            'query': {'name': name, 'page': page, 'size': size}
        })
    
    @app.route('/api/v1/data', methods=['POST'])
    def handle_data():
        content_type = request.content_type
        
        if 'application/json' in content_type:
            data = request.get_json()
        elif 'application/x-www-form-urlencoded' in content_type:
            data = request.form.to_dict()
        else:
            data = request.data.decode()
        
        return jsonify({'received': data, 'content_type': content_type})
    
    print("参数获取方式:")
    print("  URL参数: request.args.get('key')")
    print("  JSON数据: request.get_json()")
    print("  表单数据: request.form")
    print("  文件: request.files")

# ==================== 4. 认证机制 ====================
print("\n【4. API认证机制】")

if HAS_FLASK:
    api_keys = {
        'admin': 'sk-admin-123456',
        'viewer': 'sk-viewer-654321'
    }
    
    tokens = {}
    
    def generate_token(username):
        token = secrets.token_hex(32)
        tokens[token] = {
            'username': username,
            'expires': datetime.now() + timedelta(hours=24)
        }
        return token
    
    def verify_token(token):
        if token not in tokens:
            return None
        if tokens[token]['expires'] < datetime.now():
            del tokens[token]
            return None
        return tokens[token]['username']
    
    def require_api_key(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            api_key = request.headers.get('X-API-Key')
            if not api_key or api_key not in api_keys.values():
                return jsonify({'error': 'Invalid API key'}), 401
            return f(*args, **kwargs)
        return decorated
    
    def require_token(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            auth_header = request.headers.get('Authorization', '')
            if not auth_header.startswith('Bearer '):
                return jsonify({'error': 'Missing token'}), 401
            
            token = auth_header.split(' ')[1]
            username = verify_token(token)
            if not username:
                return jsonify({'error': 'Invalid or expired token'}), 401
            
            g.current_user = username
            return f(*args, **kwargs)
        return decorated
    
    @app.route('/api/v1/auth/login', methods=['POST'])
    def login():
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if username in api_keys and password == 'password123':
            token = generate_token(username)
            return jsonify({'token': token, 'expires_in': 86400})
        
        return jsonify({'error': 'Invalid credentials'}), 401
    
    @app.route('/api/v1/auth/verify', methods=['GET'])
    @require_token
    def verify():
        return jsonify({'user': g.current_user, 'status': 'authenticated'})
    
    @app.route('/api/v1/admin/servers', methods=['GET'])
    @require_api_key
    def admin_servers():
        return jsonify({'servers': servers_data})
    
    print("认证方式:")
    print("  API Key: 请求头 X-API-Key")
    print("  Bearer Token: 请求头 Authorization: Bearer <token>")
    print("  Basic Auth: request.authorization")

# ==================== 5. 错误处理 ====================
print("\n【5. 错误处理】")

if HAS_FLASK:
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'error': 'Bad request', 'message': str(error)}), 400
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.route('/api/v1/error/<int:code>')
    def trigger_error(code):
        if code == 400:
            abort(400)
        elif code == 404:
            abort(404)
        elif code == 500:
            abort(500)
        return jsonify({'ok': True})
    
    print("错误处理:")
    print("  @app.errorhandler(400) - 处理400错误")
    print("  @app.errorhandler(404) - 处理404错误")
    print("  @app.errorhandler(500) - 处理500错误")

# ==================== 6. 响应格式化 ====================
print("\n【6. 响应格式化】")

if HAS_FLASK:
    def success_response(data=None, message='Success'):
        return jsonify({
            'success': True,
            'message': message,
            'data': data,
            'timestamp': datetime.now().isoformat()
        })
    
    def error_response(message, code=400):
        return jsonify({
            'success': False,
            'error': message,
            'timestamp': datetime.now().isoformat()
        }), code
    
    def paginated_response(items, page, size, total):
        return jsonify({
            'success': True,
            'data': items,
            'pagination': {
                'page': page,
                'size': size,
                'total': total,
                'pages': (total + size - 1) // size
            }
        })
    
    @app.route('/api/v1/response/success')
    def response_success():
        return success_response({'server': 'web-01', 'status': 'running'})
    
    @app.route('/api/v1/response/error')
    def response_error():
        return error_response('Something went wrong', 400)
    
    @app.route('/api/v1/response/paginated')
    def response_paginated():
        items = [{'id': i, 'name': f'server-{i}'} for i in range(1, 6)]
        return paginated_response(items, page=1, size=10, total=5)
    
    print("响应格式:")
    print("  成功: {success: true, data: {...}, message: '...'}")
    print("  失败: {success: false, error: '...'}")
    print("  分页: {data: [...], pagination: {...}}")

# ==================== 7. 中间件 ====================
print("\n【7. 中间件】")

if HAS_FLASK:
    @app.before_request
    def before_request():
        g.start_time = time.time()
        g.request_id = secrets.token_hex(8)
    
    @app.after_request
    def after_request(response):
        elapsed = time.time() - g.start_time
        response.headers['X-Request-ID'] = g.request_id
        response.headers['X-Response-Time'] = f'{elapsed:.3f}s'
        return response
    
    @app.teardown_request
    def teardown_request(exception=None):
        pass
    
    print("中间件钩子:")
    print("  before_request - 请求前执行")
    print("  after_request - 请求后执行")
    print("  teardown_request - 请求结束后执行")

# ==================== 8. 监控API示例 ====================
print("\n【8. 监控API示例】")

if HAS_FLASK:
    metrics_data = []
    
    @app.route('/api/v1/metrics', methods=['POST'])
    def receive_metrics():
        data = request.get_json()
        data['timestamp'] = datetime.now().isoformat()
        metrics_data.append(data)
        
        if len(metrics_data) > 1000:
            metrics_data.pop(0)
        
        return jsonify({'status': 'received'})
    
    @app.route('/api/v1/metrics', methods=['GET'])
    def get_metrics():
        server = request.args.get('server')
        if server:
            filtered = [m for m in metrics_data if m.get('server') == server]
        else:
            filtered = metrics_data[-100:]
        return jsonify({'metrics': filtered})
    
    @app.route('/api/v1/metrics/latest', methods=['GET'])
    def get_latest_metrics():
        if not metrics_data:
            return jsonify({'metrics': None})
        return jsonify({'metrics': metrics_data[-1]})
    
    print("监控API:")
    print("  POST /api/v1/metrics       - 上报指标")
    print("  GET  /api/v1/metrics       - 查询指标")
    print("  GET  /api/v1/metrics/latest - 最新指标")

# ==================== 9. 运行服务器 ====================
print("\n【9. 运行服务器】")

if HAS_FLASK:
    print("""
运行Flask应用:

方式1: 直接运行
    if __name__ == '__main__':
        app.run(host='0.0.0.0', port=5000, debug=True)

方式2: 命令行运行
    export FLASK_APP=app.py
    flask run --host=0.0.0.0 --port=5000

方式3: 生产环境(使用gunicorn)
    pip install gunicorn
    gunicorn -w 4 -b 0.0.0.0:5000 app:app

测试API:
    curl http://localhost:5000/
    curl http://localhost:5000/health
    curl http://localhost:5000/api/v1/servers
""")

# ==================== 10. API文档 ====================
print("\n【10. API文档规范】")

API_DOCS = """
API文档示例:

GET /api/v1/servers
描述: 获取服务器列表
参数:
  - name: string, 可选, 服务器名称过滤
  - page: int, 可选, 页码, 默认1
  - size: int, 可选, 每页数量, 默认10
响应:
  {
    "servers": [...],
    "total": 100
  }

POST /api/v1/servers
描述: 创建服务器
请求体:
  {
    "name": "web-01",
    "ip": "192.168.1.10"
  }
响应:
  {
    "id": 1,
    "name": "web-01",
    "ip": "192.168.1.10",
    "status": "unknown"
  }
"""

print(API_DOCS)

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. Flask是轻量级Web框架,适合开发运维API
2. RESTful API设计规范: 资源名词+HTTP方法
3. 认证方式: API Key、Bearer Token、Basic Auth
4. 统一响应格式便于前端处理
5. 中间件实现请求日志、认证等通用功能
6. 生产环境使用gunicorn/uwsgi部署

SRE常用场景:
- 监控数据上报API
- 服务管理API
- 配置中心API
- 告警通知API
- 运维平台后端

练习建议:
- 实现一个完整的服务器管理API
- 添加JWT认证
- 编写API文档
- 使用Postman测试API
""")

if __name__ == '__main__' and HAS_FLASK:
    print("\n启动Flask开发服务器...")
    print("访问: http://localhost:5000")
    print("按Ctrl+C停止")
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
