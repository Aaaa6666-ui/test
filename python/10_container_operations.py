# ============================================================
# Python容器操作 - SRE云原生技能
# ============================================================
# 学习目标: 掌握Docker SDK、镜像管理、容器监控、Kubernetes API
# 运行方式: python 10_container_operations.py
# 依赖: pip install docker kubernetes
# ============================================================

import json
import subprocess
from datetime import datetime

print("=" * 60)
print("Python容器操作 - SRE云原生技能")
print("=" * 60)

try:
    import docker
    HAS_DOCKER = True
    print("✓ docker已安装")
except ImportError:
    HAS_DOCKER = False
    print("✗ docker未安装,请执行: pip install docker")

try:
    from kubernetes import client, config
    HAS_K8S = True
    print("✓ kubernetes已安装")
except ImportError:
    HAS_K8S = False
    print("✗ kubernetes未安装,请执行: pip install kubernetes")

# ==================== 1. Docker命令行 ====================
print("\n【1. Docker命令行操作】")

def docker_command(cmd):
    """执行Docker命令"""
    try:
        result = subprocess.run(
            f'docker {cmd}',
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            'success': result.returncode == 0,
            'output': result.stdout.strip(),
            'error': result.stderr.strip()
        }
    except subprocess.TimeoutExpired:
        return {'success': False, 'error': 'Command timeout'}
    except Exception as e:
        return {'success': False, 'error': str(e)}

def docker_ps():
    """列出容器"""
    result = docker_command('ps --format json')
    if result['success'] and result['output']:
        containers = []
        for line in result['output'].split('\n'):
            if line.strip():
                containers.append(json.loads(line))
        return containers
    return []

def docker_images():
    """列出镜像"""
    result = docker_command('images --format json')
    if result['success'] and result['output']:
        images = []
        for line in result['output'].split('\n'):
            if line.strip():
                images.append(json.loads(line))
        return images
    return []

print("""
Docker命令行操作:

# 列出容器
docker ps -a

# 列出镜像
docker images

# 运行容器
docker run -d --name web -p 80:80 nginx

# 停止容器
docker stop web

# 删除容器
docker rm web

# 查看日志
docker logs web

# 执行命令
docker exec web ls /app
""")

# ==================== 2. Docker SDK ====================
print("\n【2. Docker SDK操作】")

if HAS_DOCKER:
    class DockerManager:
        """Docker管理器"""
        
        def __init__(self):
            try:
                self.client = docker.from_env()
                self.available = True
            except:
                self.available = False
        
        def list_containers(self, all=False):
            """列出容器"""
            if not self.available:
                return []
            try:
                containers = self.client.containers.list(all=all)
                return [{
                    'id': c.id[:12],
                    'name': c.name,
                    'status': c.status,
                    'image': c.image.tags[0] if c.image.tags else c.image.id[:12],
                    'ports': self._get_ports(c)
                } for c in containers]
            except Exception as e:
                print(f"获取容器列表失败: {e}")
                return []
        
        def _get_ports(self, container):
            """获取端口映射"""
            ports = []
            for port in container.ports.values():
                if port:
                    for p in port:
                        ports.append(f"{p['HostPort']}->{p.get('containerPort', '')}")
            return ports
        
        def list_images(self):
            """列出镜像"""
            if not self.available:
                return []
            try:
                images = self.client.images.list()
                return [{
                    'id': i.id[:12],
                    'tags': i.tags,
                    'size': f"{i.attrs['Size'] / 1024 / 1024:.2f} MB"
                } for i in images]
            except Exception as e:
                print(f"获取镜像列表失败: {e}")
                return []
        
        def run_container(self, image, name=None, ports=None, env=None, volumes=None, detach=True):
            """运行容器"""
            if not self.available:
                return None
            try:
                container = self.client.containers.run(
                    image,
                    name=name,
                    ports=ports,
                    environment=env,
                    volumes=volumes,
                    detach=detach
                )
                return {
                    'id': container.id[:12],
                    'name': container.name,
                    'status': 'running'
                }
            except Exception as e:
                print(f"运行容器失败: {e}")
                return None
        
        def stop_container(self, container_id):
            """停止容器"""
            if not self.available:
                return False
            try:
                container = self.client.containers.get(container_id)
                container.stop()
                return True
            except Exception as e:
                print(f"停止容器失败: {e}")
                return False
        
        def start_container(self, container_id):
            """启动容器"""
            if not self.available:
                return False
            try:
                container = self.client.containers.get(container_id)
                container.start()
                return True
            except Exception as e:
                print(f"启动容器失败: {e}")
                return False
        
        def remove_container(self, container_id, force=False):
            """删除容器"""
            if not self.available:
                return False
            try:
                container = self.client.containers.get(container_id)
                container.remove(force=force)
                return True
            except Exception as e:
                print(f"删除容器失败: {e}")
                return False
        
        def get_container_logs(self, container_id, tail=100):
            """获取容器日志"""
            if not self.available:
                return ""
            try:
                container = self.client.containers.get(container_id)
                return container.logs(tail=tail).decode('utf-8')
            except Exception as e:
                print(f"获取日志失败: {e}")
                return ""
        
        def get_container_stats(self, container_id):
            """获取容器统计"""
            if not self.available:
                return None
            try:
                container = self.client.containers.get(container_id)
                stats = container.stats(stream=False)
                return {
                    'cpu_percent': self._calc_cpu_percent(stats),
                    'memory_usage': stats['memory_stats']['usage'],
                    'memory_limit': stats['memory_stats']['limit'],
                    'network_rx': stats['networks']['eth0']['rx_bytes'] if 'networks' in stats else 0,
                    'network_tx': stats['networks']['eth0']['tx_bytes'] if 'networks' in stats else 0
                }
            except Exception as e:
                print(f"获取统计失败: {e}")
                return None
        
        def _calc_cpu_percent(self, stats):
            """计算CPU使用率"""
            cpu_delta = stats['cpu_stats']['cpu_usage']['total_usage'] - \
                       stats['precpu_stats']['cpu_usage']['total_usage']
            system_delta = stats['cpu_stats']['system_cpu_usage'] - \
                          stats['precpu_stats']['system_cpu_usage']
            if system_delta > 0:
                return (cpu_delta / system_delta) * 100
            return 0
        
        def pull_image(self, image_name):
            """拉取镜像"""
            if not self.available:
                return False
            try:
                self.client.images.pull(image_name)
                return True
            except Exception as e:
                print(f"拉取镜像失败: {e}")
                return False
        
        def build_image(self, path, tag):
            """构建镜像"""
            if not self.available:
                return None
            try:
                image, logs = self.client.images.build(path=path, tag=tag)
                return image.id
            except Exception as e:
                print(f"构建镜像失败: {e}")
                return None
    
    print("""
Docker SDK使用示例:

docker = DockerManager()

# 列出容器
containers = docker.list_containers()

# 运行容器
docker.run_container('nginx:latest', name='web', ports={'80/tcp': 8080})

# 停止容器
docker.stop_container('container_id')

# 获取日志
logs = docker.get_container_logs('container_id')

# 获取统计
stats = docker.get_container_stats('container_id')
""")

# ==================== 3. Docker Compose ====================
print("\n【3. Docker Compose操作】")

DOCKER_COMPOSE_EXAMPLE = """
Docker Compose示例 (docker-compose.yml):

version: '3.8'
services:
  web:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./html:/usr/share/nginx/html
    networks:
      - frontend
  
  api:
    image: python:3.9
    command: python app.py
    volumes:
      - ./app:/app
    working_dir: /app
    networks:
      - frontend
      - backend
    environment:
      - DB_HOST=db
  
  db:
    image: mysql:8.0
    environment:
      MYSQL_ROOT_PASSWORD: secret
      MYSQL_DATABASE: app
    volumes:
      - db_data:/var/lib/mysql
    networks:
      - backend

networks:
  frontend:
  backend:

volumes:
  db_data:

命令:
  docker-compose up -d      # 启动
  docker-compose down       # 停止
  docker-compose logs -f    # 查看日志
  docker-compose ps         # 查看状态
"""

print(DOCKER_COMPOSE_EXAMPLE)

# ==================== 4. Kubernetes基础 ====================
print("\n【4. Kubernetes基础操作】")

if HAS_K8S:
    class KubernetesManager:
        """Kubernetes管理器"""
        
        def __init__(self, config_file=None):
            try:
                if config_file:
                    config.load_kube_config(config_file=config_file)
                else:
                    try:
                        config.load_incluster_config()
                    except:
                        config.load_kube_config()
                
                self.v1 = client.CoreV1Api()
                self.apps_v1 = client.AppsV1Api()
                self.available = True
            except Exception as e:
                print(f"Kubernetes连接失败: {e}")
                self.available = False
        
        def list_pods(self, namespace='default'):
            """列出Pod"""
            if not self.available:
                return []
            try:
                pods = self.v1.list_namespaced_pod(namespace)
                return [{
                    'name': p.metadata.name,
                    'namespace': p.metadata.namespace,
                    'status': p.status.phase,
                    'pod_ip': p.status.pod_ip,
                    'node': p.spec.node_name
                } for p in pods.items]
            except Exception as e:
                print(f"获取Pod列表失败: {e}")
                return []
        
        def list_services(self, namespace='default'):
            """列出Service"""
            if not self.available:
                return []
            try:
                services = self.v1.list_namespaced_service(namespace)
                return [{
                    'name': s.metadata.name,
                    'namespace': s.metadata.namespace,
                    'type': s.spec.type,
                    'cluster_ip': s.spec.cluster_ip,
                    'ports': [{'port': p.port, 'target_port': p.target_port} for p in s.spec.ports]
                } for s in services.items]
            except Exception as e:
                print(f"获取Service列表失败: {e}")
                return []
        
        def list_deployments(self, namespace='default'):
            """列出Deployment"""
            if not self.available:
                return []
            try:
                deployments = self.apps_v1.list_namespaced_deployment(namespace)
                return [{
                    'name': d.metadata.name,
                    'namespace': d.metadata.namespace,
                    'replicas': d.spec.replicas,
                    'available': d.status.available_replicas or 0,
                    'image': d.spec.template.spec.containers[0].image
                } for d in deployments.items]
            except Exception as e:
                print(f"获取Deployment列表失败: {e}")
                return []
        
        def get_pod_logs(self, pod_name, namespace='default', tail_lines=100):
            """获取Pod日志"""
            if not self.available:
                return ""
            try:
                logs = self.v1.read_namespaced_pod_log(
                    name=pod_name,
                    namespace=namespace,
                    tail_lines=tail_lines
                )
                return logs
            except Exception as e:
                print(f"获取Pod日志失败: {e}")
                return ""
        
        def scale_deployment(self, name, replicas, namespace='default'):
            """扩缩容Deployment"""
            if not self.available:
                return False
            try:
                self.apps_v1.patch_namespaced_deployment_scale(
                    name=name,
                    namespace=namespace,
                    body={'spec': {'replicas': replicas}}
                )
                return True
            except Exception as e:
                print(f"扩缩容失败: {e}")
                return False
        
        def restart_deployment(self, name, namespace='default'):
            """重启Deployment"""
            if not self.available:
                return False
            try:
                self.apps_v1.patch_namespaced_deployment(
                    name=name,
                    namespace=namespace,
                    body={'spec': {'template': {'metadata': {'annotations': {
                        'kubectl.kubernetes.io/restartedAt': datetime.now().isoformat()
                    }}}}
                )
                return True
            except Exception as e:
                print(f"重启失败: {e}")
                return False
    
    print("""
Kubernetes SDK使用示例:

k8s = KubernetesManager()

# 列出Pod
pods = k8s.list_pods(namespace='default')

# 列出Service
services = k8s.list_services()

# 列出Deployment
deployments = k8s.list_deployments()

# 获取Pod日志
logs = k8s.get_pod_logs('pod-name')

# 扩缩容
k8s.scale_deployment('app', replicas=3)

# 重启Deployment
k8s.restart_deployment('app')
""")

# ==================== 5. 容器监控 ====================
print("\n【5. 容器监控】")

class ContainerMonitor:
    """容器监控"""
    
    def __init__(self, docker_manager=None):
        self.docker = docker_manager
    
    def collect_metrics(self):
        """采集指标"""
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'containers': []
        }
        
        if self.docker and self.docker.available:
            for container in self.docker.list_containers():
                if container['status'] == 'running':
                    stats = self.docker.get_container_stats(container['id'])
                    if stats:
                        metrics['containers'].append({
                            'name': container['name'],
                            'cpu_percent': stats['cpu_percent'],
                            'memory_usage': stats['memory_usage'],
                            'memory_limit': stats['memory_limit']
                        })
        
        return metrics
    
    def check_health(self):
        """健康检查"""
        issues = []
        
        if self.docker and self.docker.available:
            for container in self.docker.list_containers():
                if container['status'] != 'running':
                    issues.append({
                        'container': container['name'],
                        'issue': f"容器状态异常: {container['status']}"
                    })
        
        return issues

print("""
容器监控指标:
- CPU使用率
- 内存使用量/限制
- 网络IO
- 磁盘IO
- 容器状态
- 重启次数
""")

# ==================== 6. 镜像管理 ====================
print("\n【6. 镜像管理】")

IMAGE_MANAGEMENT = """
镜像管理最佳实践:

1. 镜像构建
   - 使用多阶段构建减小镜像大小
   - 使用.dockerignore排除不必要文件
   - 使用特定版本标签,避免latest

2. 镜像仓库
   - Docker Hub: 公开镜像
   - Harbor: 私有仓库
   - 阿里云/腾讯云容器镜像服务

3. 镜像安全
   - 定期扫描漏洞
   - 使用最小化基础镜像
   - 不以root用户运行

4. 镜像清理
   - 定期清理无用镜像
   - 设置保留策略

示例Dockerfile:

FROM python:3.9-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.9-slim
WORKDIR /app
COPY --from=builder /usr/local/lib/python3.9/site-packages /usr/local/lib/python3.9/site-packages
COPY . .
USER nobody
CMD ["python", "app.py"]
"""

print(IMAGE_MANAGEMENT)

# ==================== 7. 实用脚本 ====================
print("\n【7. 实用脚本示例】")

SCRIPTS = """
常用运维脚本:

1. 批量清理停止的容器
   docker container prune -f

2. 批量清理无用镜像
   docker image prune -a -f

3. 查看容器资源使用
   docker stats --no-stream

4. 导出镜像
   docker save -o image.tar nginx:latest

5. 导入镜像
   docker load -i image.tar

6. 查看容器IP
   docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' container_name

7. 进入容器
   docker exec -it container_name /bin/bash

8. 查看容器进程
   docker top container_name
"""

print(SCRIPTS)

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. Docker SDK实现Python管理容器
2. Docker Compose管理多容器应用
3. Kubernetes SDK管理K8s资源
4. 容器监控采集资源指标
5. 镜像管理保证安全和效率

SRE常用场景:
- 容器化应用部署
- 容器监控告警
- 自动扩缩容
- 日志采集
- 镜像构建发布
- 容器故障排查

练习建议:
- 编写Dockerfile构建应用镜像
- 使用Docker SDK管理容器生命周期
- 编写容器健康检查脚本
- 实现Kubernetes Deployment管理
""")

# ==================== 依赖安装说明 ====================
print("\n" + "=" * 60)
print("【依赖安装】")
print("=" * 60)
print("""
pip install docker          # Docker SDK
pip install kubernetes      # Kubernetes客户端
pip install pyyaml          # YAML解析(K8s配置)
""")
