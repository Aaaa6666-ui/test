# ============================================================
# Python自动化任务 - SRE核心技能
# ============================================================
# 学习目标: 掌握定时任务、批量操作、配置管理、服务巡检
# 运行方式: python 07_automation_tasks.py
# 依赖: pip install schedule
# ============================================================

import os
import time
import json
import subprocess
import threading
from datetime import datetime, timedelta
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

print("=" * 60)
print("Python自动化任务 - SRE核心技能")
print("=" * 60)

try:
    import schedule
    HAS_SCHEDULE = True
    print("✓ schedule已安装")
except ImportError:
    HAS_SCHEDULE = False
    print("✗ schedule未安装,请执行: pip install schedule")

# ==================== 1. 定时任务基础 ====================
print("\n【1. 定时任务基础】")

def simple_timer_task():
    """简单定时任务"""
    print(f"  执行时间: {datetime.now().strftime('%H:%M:%S')}")

print("简单定时器示例:")
for i in range(3):
    print(f"  等待 {i+1} 秒...")
    time.sleep(1)
    simple_timer_task()

# ==================== 2. schedule库 ====================
print("\n【2. schedule库使用】")

if HAS_SCHEDULE:
    def job_monitor():
        """监控任务"""
        print(f"  [监控] {datetime.now().strftime('%H:%M:%S')} - 系统检查完成")
    
    def job_backup():
        """备份任务"""
        print(f"  [备份] {datetime.now().strftime('%H:%M:%S')} - 备份完成")
    
    def job_report():
        """报告任务"""
        print(f"  [报告] {datetime.now().strftime('%H:%M:%S')} - 报告生成完成")
    
    print("schedule任务配置示例:")
    print("  schedule.every(10).seconds.do(job_monitor)   # 每10秒")
    print("  schedule.every().day.at('10:00').do(job_backup)  # 每天10点")
    print("  schedule.every().monday.do(job_report)  # 每周一")
    
    schedule.every(2).seconds.do(job_monitor)
    
    print("\n运行定时任务(3次):")
    for i in range(3):
        schedule.run_pending()
        time.sleep(2)
    
    schedule.clear()

# ==================== 3. 自定义定时任务类 ====================
print("\n【3. 自定义定时任务类】")

class TaskScheduler:
    """任务调度器"""
    
    def __init__(self):
        self.tasks = []
        self.running = False
    
    def add_task(self, name, func, interval_seconds):
        """添加任务"""
        self.tasks.append({
            'name': name,
            'func': func,
            'interval': interval_seconds,
            'last_run': None,
            'next_run': datetime.now()
        })
    
    def run_once(self):
        """执行一次检查"""
        now = datetime.now()
        for task in self.tasks:
            if task['next_run'] <= now:
                try:
                    task['func']()
                    task['last_run'] = now
                    task['next_run'] = now + timedelta(seconds=task['interval'])
                except Exception as e:
                    print(f"  任务 {task['name']} 执行失败: {e}")
    
    def start(self, duration=10):
        """启动调度器"""
        self.running = True
        end_time = datetime.now() + timedelta(seconds=duration)
        
        while self.running and datetime.now() < end_time:
            self.run_once()
            time.sleep(1)
    
    def stop(self):
        """停止调度器"""
        self.running = False
    
    def list_tasks(self):
        """列出所有任务"""
        for task in self.tasks:
            print(f"  {task['name']}: 间隔{task['interval']}秒, 下次执行{task['next_run'].strftime('%H:%M:%S')}")

def task_cpu_check():
    print(f"  [CPU检查] {datetime.now().strftime('%H:%M:%S')}")

def task_memory_check():
    print(f"  [内存检查] {datetime.now().strftime('%H:%M:%S')}")

scheduler = TaskScheduler()
scheduler.add_task('CPU监控', task_cpu_check, 2)
scheduler.add_task('内存监控', task_memory_check, 3)

print("任务列表:")
scheduler.list_tasks()

print("\n运行调度器(5秒):")
scheduler.start(5)

# ==================== 4. 批量操作 ====================
print("\n【4. 批量操作】")

def execute_command(host, command):
    """在指定主机执行命令(模拟)"""
    time.sleep(0.1)
    return {
        'host': host,
        'command': command,
        'output': f'执行成功: {command}',
        'status': 'success'
    }

def batch_execute(hosts, command, max_workers=5):
    """批量执行命令"""
    results = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(execute_command, host, command): host for host in hosts}
        
        for future in as_completed(futures):
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                results.append({
                    'host': futures[future],
                    'error': str(e),
                    'status': 'failed'
                })
    
    return results

hosts = ['web-01', 'web-02', 'web-03', 'db-01', 'cache-01']
print(f"批量执行命令: uptime")
print(f"目标主机: {hosts}")

results = batch_execute(hosts, 'uptime')
for r in results:
    print(f"  {r['host']}: {r['status']}")

# ==================== 5. 配置管理 ====================
print("\n【5. 配置管理】")

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file='automation_config.json'):
        self.config_file = Path(config_file)
        self.config = self._load_config()
    
    def _load_config(self):
        """加载配置"""
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return self._default_config()
    
    def _default_config(self):
        """默认配置"""
        return {
            'servers': [
                {'name': 'web-01', 'ip': '192.168.1.10', 'role': 'web'},
                {'name': 'web-02', 'ip': '192.168.1.11', 'role': 'web'},
                {'name': 'db-01', 'ip': '192.168.1.20', 'role': 'database'}
            ],
            'monitoring': {
                'interval': 60,
                'thresholds': {
                    'cpu': 80,
                    'memory': 85,
                    'disk': 90
                }
            },
            'alerts': {
                'email': 'admin@example.com',
                'enabled': True
            }
        }
    
    def save(self):
        """保存配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    def get_servers(self, role=None):
        """获取服务器列表"""
        servers = self.config.get('servers', [])
        if role:
            return [s for s in servers if s.get('role') == role]
        return servers
    
    def get_threshold(self, metric):
        """获取阈值"""
        return self.config.get('monitoring', {}).get('thresholds', {}).get(metric, 80)
    
    def update_threshold(self, metric, value):
        """更新阈值"""
        if 'monitoring' not in self.config:
            self.config['monitoring'] = {'thresholds': {}}
        if 'thresholds' not in self.config['monitoring']:
            self.config['monitoring']['thresholds'] = {}
        self.config['monitoring']['thresholds'][metric] = value
        self.save()

config_mgr = ConfigManager()
print(f"服务器列表: {[s['name'] for s in config_mgr.get_servers()]}")
print(f"CPU阈值: {config_mgr.get_threshold('cpu')}%")

config_mgr.save()

# ==================== 6. 服务巡检 ====================
print("\n【6. 服务巡检】")

class ServiceInspector:
    """服务巡检器"""
    
    def __init__(self, servers):
        self.servers = servers
    
    def check_server(self, server):
        """检查单个服务器"""
        return {
            'name': server['name'],
            'ip': server['ip'],
            'status': 'healthy',
            'checks': {
                'cpu': 45,
                'memory': 60,
                'disk': 70,
                'network': 'ok'
            }
        }
    
    def inspect_all(self):
        """巡检所有服务器"""
        results = []
        
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(self.check_server, s) for s in self.servers]
            
            for future in as_completed(futures):
                try:
                    results.append(future.result())
                except Exception as e:
                    print(f"巡检失败: {e}")
        
        return results
    
    def generate_report(self, results):
        """生成巡检报告"""
        report = f"""
服务巡检报告
====================
时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
服务器数: {len(results)}

"""
        for r in results:
            report += f"{r['name']} ({r['ip']}): {r['status']}\n"
            for check, value in r['checks'].items():
                report += f"  {check}: {value}\n"
        
        return report

inspector = ServiceInspector(config_mgr.get_servers())
inspection_results = inspector.inspect_all()
print(inspector.generate_report(inspection_results))

# ==================== 7. 自动备份 ====================
print("\n【7. 自动备份】")

class BackupManager:
    """备份管理器"""
    
    def __init__(self, backup_dir='backups'):
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
    
    def backup_file(self, source, backup_name=None):
        """备份文件"""
        source = Path(source)
        if not source.exists():
            print(f"源文件不存在: {source}")
            return None
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = backup_name or f"{source.stem}_{timestamp}{source.suffix}"
        backup_path = self.backup_dir / backup_name
        
        import shutil
        shutil.copy2(source, backup_path)
        
        print(f"✓ 备份完成: {backup_path}")
        return backup_path
    
    def backup_directory(self, source, backup_name=None):
        """备份目录"""
        source = Path(source)
        if not source.exists():
            print(f"源目录不存在: {source}")
            return None
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = backup_name or f"{source.name}_{timestamp}"
        backup_path = self.backup_dir / backup_name
        
        import shutil
        shutil.copytree(source, backup_path)
        
        print(f"✓ 目录备份完成: {backup_path}")
        return backup_path
    
    def list_backups(self):
        """列出所有备份"""
        return list(self.backup_dir.iterdir())
    
    def clean_old_backups(self, days=7):
        """清理旧备份"""
        cutoff = datetime.now() - timedelta(days=days)
        cleaned = 0
        
        for backup in self.backup_dir.iterdir():
            mtime = datetime.fromtimestamp(backup.stat().st_mtime)
            if mtime < cutoff:
                if backup.is_file():
                    backup.unlink()
                else:
                    import shutil
                    shutil.rmtree(backup)
                cleaned += 1
        
        print(f"✓ 清理了 {cleaned} 个旧备份")
        return cleaned

# ==================== 8. 自动化部署 ====================
print("\n【8. 自动化部署】")

class DeploymentManager:
    """部署管理器"""
    
    def __init__(self):
        self.deployment_log = []
    
    def deploy(self, server, app_name, version):
        """部署应用"""
        steps = [
            ('停止服务', self._stop_service),
            ('备份旧版本', self._backup_old),
            ('下载新版本', self._download_new),
            ('更新配置', self._update_config),
            ('启动服务', self._start_service),
            ('健康检查', self._health_check)
        ]
        
        result = {
            'server': server,
            'app': app_name,
            'version': version,
            'status': 'success',
            'steps': []
        }
        
        for step_name, step_func in steps:
            try:
                step_result = step_func(server, app_name, version)
                result['steps'].append({
                    'name': step_name,
                    'status': 'success',
                    'output': step_result
                })
            except Exception as e:
                result['steps'].append({
                    'name': step_name,
                    'status': 'failed',
                    'error': str(e)
                })
                result['status'] = 'failed'
                break
        
        self.deployment_log.append(result)
        return result
    
    def _stop_service(self, server, app, version):
        return f"服务已停止"
    
    def _backup_old(self, server, app, version):
        return f"备份完成"
    
    def _download_new(self, server, app, version):
        return f"下载 v{version} 完成"
    
    def _update_config(self, server, app, version):
        return f"配置已更新"
    
    def _start_service(self, server, app, version):
        return f"服务已启动"
    
    def _health_check(self, server, app, version):
        return f"健康检查通过"
    
    def rollback(self, server, app_name):
        """回滚部署"""
        print(f"回滚 {server} 上的 {app_name}")
        return {'status': 'success', 'message': '回滚完成'}

deployer = DeploymentManager()
result = deployer.deploy('web-01', 'myapp', '1.0.0')
print(f"部署结果: {result['status']}")
for step in result['steps']:
    print(f"  {step['name']}: {step['status']}")

# ==================== 9. 任务编排 ====================
print("\n【9. 任务编排】")

class TaskOrchestrator:
    """任务编排器"""
    
    def __init__(self):
        self.tasks = {}
        self.dependencies = {}
    
    def register_task(self, name, func, dependencies=None):
        """注册任务"""
        self.tasks[name] = func
        self.dependencies[name] = dependencies or []
    
    def run_task(self, name, context=None):
        """运行任务"""
        if name not in self.tasks:
            return {'error': f'任务 {name} 不存在'}
        
        for dep in self.dependencies[name]:
            if dep not in context.get('completed', []):
                return {'error': f'依赖任务 {dep} 未完成'}
        
        try:
            result = self.tasks[name](context)
            return {'status': 'success', 'result': result}
        except Exception as e:
            return {'status': 'failed', 'error': str(e)}
    
    def run_all(self):
        """运行所有任务"""
        context = {'completed': []}
        results = {}
        
        for name in self.tasks:
            result = self.run_task(name, context)
            results[name] = result
            
            if result.get('status') == 'success':
                context['completed'].append(name)
        
        return results

def task_init(context):
    print("  [初始化] 环境准备完成")
    return "initialized"

def task_deploy(context):
    print("  [部署] 应用部署完成")
    return "deployed"

def task_verify(context):
    print("  [验证] 验证通过")
    return "verified"

orchestrator = TaskOrchestrator()
orchestrator.register_task('init', task_init)
orchestrator.register_task('deploy', task_deploy, dependencies=['init'])
orchestrator.register_task('verify', task_verify, dependencies=['deploy'])

print("执行任务编排:")
results = orchestrator.run_all()
for name, result in results.items():
    print(f"  {name}: {result['status']}")

# 清理
if Path('automation_config.json').exists():
    Path('automation_config.json').unlink()

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. schedule库实现简单定时任务
2. ThreadPoolExecutor实现并发批量操作
3. 配置文件管理实现灵活配置
4. 服务巡检是SRE日常工作
5. 自动备份保证数据安全
6. 任务编排实现复杂工作流

SRE常用场景:
- 定时巡检脚本
- 批量服务器操作
- 自动化部署
- 配置同步
- 日志清理
- 数据备份

练习建议:
- 写一个每分钟执行的监控脚本
- 实现批量服务器命令执行
- 编写一个完整的巡检报告生成器
""")
