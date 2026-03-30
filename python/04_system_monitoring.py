#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Python系统监控脚本 - SRE核心技能

本脚本使用psutil库实现对系统的全面监控，包括：
1. 系统基本信息
2. CPU使用率和状态
3. 内存使用情况
4. 磁盘分区和使用率
5. 网络流量和接口
6. 进程资源占用
7. 常用端口检测
8. 服务状态监控
9. 告警系统
10. 综合健康检查

使用方法：
    python 04_system_monitoring.py

依赖：
    pip install psutil
"""

# 导入必要的库
import os          # 操作系统相关功能
import platform    # 系统信息获取
import socket      # 网络相关功能
import subprocess  # 执行系统命令
from datetime import datetime  # 处理日期时间

# 打印标题
print("=" * 60)
print("Python系统监控 - SRE核心技能")
print("=" * 60)

# 尝试导入psutil库，这是监控系统的核心库
try:
    import psutil
    HAS_PSUTIL = True
    print("✓ psutil已安装")
except ImportError:
    HAS_PSUTIL = False
    print("✗ psutil未安装,请执行: pip install psutil")

# ==================== 1. 系统信息 ====================
print("\n【1. 系统信息】")

def get_system_info():
    """
    获取系统基本信息
    
    返回值:
        dict: 包含系统信息的字典
    """
    # 创建一个字典存储系统信息
    info = {
        "system": platform.system(),      # 操作系统类型（Windows/Linux/Mac）
        "release": platform.release(),    # 操作系统版本
        "version": platform.version(),    # 操作系统详细版本
        "hostname": socket.gethostname(),  # 主机名
        "architecture": platform.machine(),  # 系统架构（x86_64/arm64等）
        "processor": platform.processor(),  # 处理器信息
        "python_version": platform.python_version()  # Python版本
    }
    
    # 如果安装了psutil，获取启动时间
    if HAS_PSUTIL:
        # psutil.boot_time()返回系统启动的时间戳
        # datetime.fromtimestamp()将时间戳转换为可读时间
        # strftime()格式化时间为字符串
        info["boot_time"] = datetime.fromtimestamp(psutil.boot_time()).strftime('%Y-%m-%d %H:%M:%S')
    
    return info

# 调用函数获取系统信息
sys_info = get_system_info()

# 打印系统信息
print(f"操作系统: {sys_info['system']} {sys_info['release']}")
print(f"主机名: {sys_info['hostname']}")
print(f"架构: {sys_info['architecture']}")
print(f"Python版本: {sys_info['python_version']}")

# 如果有启动时间信息，打印出来
if 'boot_time' in sys_info:
    print(f"启动时间: {sys_info['boot_time']}")

# ==================== 2. CPU监控 ====================
print("\n【2. CPU监控】")

def get_cpu_info():
    """
    获取CPU信息
    
    返回值:
        dict: 包含CPU信息的字典
    """
    info = {}
    
    if HAS_PSUTIL:
        # 获取物理核心数（logical=False）
        info["cores_physical"] = psutil.cpu_count(logical=False)
        # 获取逻辑核心数（包含超线程）
        info["cores_logical"] = psutil.cpu_count()
        # 获取CPU使用率（interval=1表示等待1秒后获取）
        info["usage_percent"] = psutil.cpu_percent(interval=1)
        # 获取每个核心的使用率
        info["usage_per_cpu"] = psutil.cpu_percent(interval=1, percpu=True)
        # 获取CPU频率信息
        info["freq"] = psutil.cpu_freq()
        
        # 尝试获取CPU温度（不是所有系统都支持）
        temps = psutil.sensors_temperatures()
        if temps:
            info["temperature"] = temps
    else:
        # 如果没有psutil，尝试在Windows上获取CPU使用率
        try:
            if platform.system() == 'Windows':
                # 使用wmic命令获取CPU使用率
                result = subprocess.run(['wmic', 'cpu', 'get', 'loadpercentage'], 
                                      capture_output=True, text=True, timeout=10)
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    info["usage_percent"] = float(lines[1].strip())
        except:
            # 如果出错，什么也不做
            pass
    
    return info

# 调用函数获取CPU信息
cpu_info = get_cpu_info()

# 打印CPU信息
if HAS_PSUTIL:
    print(f"物理核心: {cpu_info.get('cores_physical', 'N/A')}")
    print(f"逻辑核心: {cpu_info.get('cores_logical', 'N/A')}")
    print(f"CPU使用率: {cpu_info.get('usage_percent', 'N/A')}%")
    print(f"各核心使用率: {cpu_info.get('usage_per_cpu', [])}")
    if cpu_info.get('freq'):
        print(f"CPU频率: {cpu_info['freq'].current:.0f} MHz")
else:
    print(f"CPU使用率: {cpu_info.get('usage_percent', 'N/A')}%")

# ==================== 3. 内存监控 ====================
print("\n【3. 内存监控】")

def get_memory_info():
    """
    获取内存信息
    
    返回值:
        dict: 包含内存信息的字典
    """
    info = {}
    
    if HAS_PSUTIL:
        # 获取内存信息
        mem = psutil.virtual_memory()
        info["total"] = mem.total       # 总内存
        info["available"] = mem.available  # 可用内存
        info["used"] = mem.used         # 已用内存
        info["free"] = mem.free         # 空闲内存
        info["percent"] = mem.percent     # 使用率
        
        # 获取交换分区信息
        swap = psutil.swap_memory()
        info["swap_total"] = swap.total    # 交换分区总量
        info["swap_used"] = swap.used      # 已用交换分区
        info["swap_percent"] = swap.percent  # 交换分区使用率
    else:
        # 如果没有psutil，尝试在Windows上获取内存信息
        try:
            if platform.system() == 'Windows':
                result = subprocess.run(['wmic', 'OS', 'get', 'TotalVisibleMemorySize,FreePhysicalMemory'], 
                                      capture_output=True, text=True, timeout=10)
        except:
            pass
    
    return info

def format_bytes(bytes_value):
    """
    格式化字节数，转换为更易读的单位
    
    参数:
        bytes_value: 字节数（整数）
    
    返回值:
        str: 格式化后的字符串
    """
    # 单位列表，从字节到拍字节
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024
    return f"{bytes_value:.2f} PB"

# 调用函数获取内存信息
mem_info = get_memory_info()

# 打印内存信息
if HAS_PSUTIL:
    print(f"总内存: {format_bytes(mem_info['total'])}")
    print(f"已用内存: {format_bytes(mem_info['used'])}")
    print(f"可用内存: {format_bytes(mem_info['available'])}")
    print(f"使用率: {mem_info['percent']}%")
    print(f"交换分区: {format_bytes(mem_info['swap_total'])} (已用 {mem_info['swap_percent']}%)")

# ==================== 4. 磁盘监控 ====================
print("\n【4. 磁盘监控】")

def get_disk_info():
    """
    获取磁盘信息
    
    返回值:
        list: 包含磁盘信息的列表
    """
    disks = []
    
    if HAS_PSUTIL:
        # 获取所有磁盘分区
        for partition in psutil.disk_partitions():
            try:
                # 获取分区使用情况
                usage = psutil.disk_usage(partition.mountpoint)
                # 添加分区信息到列表
                disks.append({
                    "device": partition.device,        # 设备名称
                    "mountpoint": partition.mountpoint,  # 挂载点
                    "fstype": partition.fstype,        # 文件系统类型
                    "total": usage.total,              # 总容量
                    "used": usage.used,                # 已用容量
                    "free": usage.free,                # 可用容量
                    "percent": usage.percent            # 使用率
                })
            except PermissionError:
                # 如果没有权限访问该分区，跳过
                continue
        
        # 获取磁盘IO统计
        io = psutil.disk_io_counters()
        if io:
            disks.append({
                "io_read_bytes": io.read_bytes,      # 读取字节数
                "io_write_bytes": io.write_bytes,    # 写入字节数
                "io_read_count": io.read_count,      # 读取次数
                "io_write_count": io.write_count     # 写入次数
            })
    
    return disks

# 调用函数获取磁盘信息
disk_info = get_disk_info()

# 打印磁盘信息
if HAS_PSUTIL:
    for disk in disk_info:
        if "mountpoint" in disk:  # 只打印分区信息，跳过IO统计
            print(f"磁盘 {disk['mountpoint']}:")
            print(f"  总容量: {format_bytes(disk['total'])}")
            print(f"  已用: {format_bytes(disk['used'])}")
            print(f"  可用: {format_bytes(disk['free'])}")
            print(f"  使用率: {disk['percent']}%")

# ==================== 5. 网络监控 ====================
print("\n【5. 网络监控】")

def get_network_info():
    """
    获取网络信息
    
    返回值:
        dict: 包含网络信息的字典
    """
    info = {}
    
    if HAS_PSUTIL:
        # 获取网络IO统计
        net_io = psutil.net_io_counters()
        info["bytes_sent"] = net_io.bytes_sent      # 发送字节数
        info["bytes_recv"] = net_io.bytes_recv      # 接收字节数
        info["packets_sent"] = net_io.packets_sent  # 发送数据包数
        info["packets_recv"] = net_io.packets_recv  # 接收数据包数
        info["errin"] = net_io.errin                # 接收错误数
        info["errout"] = net_io.errout              # 发送错误数
        
        # 获取网络接口信息
        info["interfaces"] = {}
        for name, addrs in psutil.net_if_addrs().items():
            for addr in addrs:
                if addr.family == socket.AF_INET:  # 只获取IPv4地址
                    info["interfaces"][name] = addr.address
        
        # 获取网络连接数
        info["connections_count"] = len(psutil.net_connections())
    
    return info

# 调用函数获取网络信息
net_info = get_network_info()

# 打印网络信息
if HAS_PSUTIL:
    print(f"发送流量: {format_bytes(net_info['bytes_sent'])}")
    print(f"接收流量: {format_bytes(net_info['bytes_recv'])}")
    print(f"发送包数: {net_info['packets_sent']}")
    print(f"接收包数: {net_info['packets_recv']}")
    print(f"网络接口:")
    for name, ip in net_info.get('interfaces', {}).items():
        print(f"  {name}: {ip}")

# ==================== 6. 进程监控 ====================
print("\n【6. 进程监控】")

def get_process_info(sort_by='memory', limit=10):
    """
    获取进程信息
    
    参数:
        sort_by: 排序方式，'memory'按内存使用排序，'cpu'按CPU使用排序
        limit: 返回进程数量限制
    
    返回值:
        list: 进程信息列表
    """
    if not HAS_PSUTIL:
        return []
    
    processes = []
    # 遍历所有进程，获取指定的信息
    for proc in psutil.process_iter(['pid', 'name', 'username', 'memory_percent', 'cpu_percent']):
        try:
            # 添加进程信息到列表
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            # 如果进程不存在或没有权限，跳过
            pass
    
    # 按指定方式排序
    if sort_by == 'memory':
        # 按内存使用率降序排序
        processes.sort(key=lambda x: x.get('memory_percent') or 0, reverse=True)
    elif sort_by == 'cpu':
        # 按CPU使用率降序排序
        processes.sort(key=lambda x: x.get('cpu_percent') or 0, reverse=True)
    
    # 返回前limit个进程
    return processes[:limit]

def find_process(name):
    """
    根据名称查找进程
    
    参数:
        name: 进程名称
    
    返回值:
        list: 匹配的进程列表
    """
    if not HAS_PSUTIL:
        return []
    
    found = []
    # 遍历所有进程
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            # 检查进程名称是否包含指定名称
            if name.lower() in proc.info['name'].lower():
                found.append(proc.info)
        except:
            # 如果出错，跳过
            pass
    
    return found

# 打印内存占用最高的5个进程
if HAS_PSUTIL:
    print("内存占用TOP 5进程:")
    # 打印表头
    print(f"{'PID':<10} {'进程名':<25} {'内存%':<10}")
    print("-" * 45)
    # 调用函数获取进程信息并打印
    for p in get_process_info('memory', 5):
        print(f"{p['pid']:<10} {p['name']:<25} {p.get('memory_percent', 0):.2f}%")

# ==================== 7. 端口检测 ====================
print("\n【7. 端口检测】")

def check_port(host, port, timeout=1):
    """
    检测端口是否开放
    
    参数:
        host: 主机名或IP地址
        port: 端口号
        timeout: 超时时间（秒）
    
    返回值:
        bool: 端口是否开放
    """
    try:
        # 创建TCP套接字
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 设置超时时间
        sock.settimeout(timeout)
        # 尝试连接
        # connect_ex()返回0表示成功，其他值表示失败
        result = sock.connect_ex((host, port))
        # 关闭套接字
        sock.close()
        # 返回是否成功
        return result == 0
    except:
        # 如果出错，返回False
        return False

def scan_common_ports(host='localhost'):
    """
    扫描常用端口
    
    参数:
        host: 主机名或IP地址
    
    返回值:
        list: 端口扫描结果列表
    """
    # 常用端口及其对应的服务
    common_ports = {
        22: "SSH",          # 远程登录
        80: "HTTP",         # 网页服务
        443: "HTTPS",       # 加密网页服务
        3306: "MySQL",      # 数据库
        5432: "PostgreSQL",  # 数据库
        6379: "Redis",       # 缓存
        27017: "MongoDB",    # 数据库
        8080: "HTTP-Alt",    # 备用网页服务
        9090: "Prometheus",  # 监控系统
        3000: "Grafana"      # 监控可视化
    }
    
    results = []
    # 遍历所有常用端口
    for port, service in common_ports.items():
        # 检查端口是否开放
        is_open = check_port(host, port)
        # 添加结果到列表
        results.append({
            "port": port,
            "service": service,
            "status": "open" if is_open else "closed"
        })
    
    return results

# 扫描常用端口并打印结果
print("常用端口扫描:")
for result in scan_common_ports():
    # 根据状态显示不同的图标
    status_icon = "✓" if result['status'] == 'open' else "✗"
    print(f"  {status_icon} {result['service']} ({result['port']}): {result['status']}")

# ==================== 8. 服务状态检测 ====================
print("\n【8. 服务状态检测】")

def check_service_windows(service_name):
    """
    检测Windows服务状态
    
    参数:
        service_name: 服务名称
    
    返回值:
        str: 服务状态（running/stopped/unknown/error）
    """
    try:
        # 使用sc命令查询服务状态
        result = subprocess.run(['sc', 'query', service_name], 
                              capture_output=True, text=True, timeout=5)
        # 检查输出中是否包含RUNNING
        if 'RUNNING' in result.stdout:
            return 'running'
        # 检查输出中是否包含STOPPED
        elif 'STOPPED' in result.stdout:
            return 'stopped'
        else:
            return 'unknown'
    except:
        return 'error'

def check_service_linux(service_name):
    """
    检测Linux服务状态
    
    参数:
        service_name: 服务名称
    
    返回值:
        str: 服务状态（running/stopped/error）
    """
    try:
        # 使用systemctl命令检查服务状态
        result = subprocess.run(['systemctl', 'is-active', service_name], 
                              capture_output=True, text=True, timeout=5)
        # 命令返回0表示服务运行中
        if result.returncode == 0:
            return 'running'
        else:
            return 'stopped'
    except:
        return 'error'

# 根据操作系统类型检测服务状态
if platform.system() == 'Windows':
    # Windows常用服务
    services = ['Winmgmt', 'Spooler', 'Themes']
    print("Windows服务状态:")
    for svc in services:
        status = check_service_windows(svc)
        print(f"  {svc}: {status}")

# ==================== 9. 监控告警类 ====================
print("\n【9. 监控告警类】")

class SystemMonitor:
    """
    系统监控类，用于监控系统状态并生成告警
    """
    
    def __init__(self, cpu_threshold=80, memory_threshold=85, disk_threshold=90):
        """
        初始化监控器
        
        参数:
            cpu_threshold: CPU使用率告警阈值
            memory_threshold: 内存使用率告警阈值
            disk_threshold: 磁盘使用率告警阈值
        """
        self.cpu_threshold = cpu_threshold       # CPU告警阈值
        self.memory_threshold = memory_threshold  # 内存告警阈值
        self.disk_threshold = disk_threshold      # 磁盘告警阈值
        self.alerts = []  # 告警列表
    
    def check_cpu(self):
        """
        检查CPU使用率
        
        返回值:
            float: CPU使用率
        """
        if not HAS_PSUTIL:
            return None
        
        # 获取CPU使用率
        usage = psutil.cpu_percent(interval=1)
        # 如果超过阈值，添加告警
        if usage > self.cpu_threshold:
            # 根据使用率确定告警级别
            level = "warning" if usage < 90 else "critical"
            self.alerts.append({
                "type": "cpu",
                "level": level,
                "message": f"CPU使用率过高: {usage}%",
                "value": usage
            })
        return usage
    
    def check_memory(self):
        """
        检查内存使用率
        
        返回值:
            float: 内存使用率
        """
        if not HAS_PSUTIL:
            return None
        
        # 获取内存信息
        mem = psutil.virtual_memory()
        # 如果超过阈值，添加告警
        if mem.percent > self.memory_threshold:
            # 根据使用率确定告警级别
            level = "warning" if mem.percent < 90 else "critical"
            self.alerts.append({
                "type": "memory",
                "level": level,
                "message": f"内存使用率过高: {mem.percent}%",
                "value": mem.percent
            })
        return mem.percent
    
    def check_disk(self):
        """
        检查磁盘使用率
        
        返回值:
            list: 磁盘告警列表
        """
        if not HAS_PSUTIL:
            return []
        
        disk_alerts = []
        # 遍历所有磁盘分区
        for partition in psutil.disk_partitions():
            try:
                # 获取分区使用情况
                usage = psutil.disk_usage(partition.mountpoint)
                # 如果超过阈值，添加告警
                if usage.percent > self.disk_threshold:
                    # 根据使用率确定告警级别
                    level = "warning" if usage.percent < 95 else "critical"
                    alert = {
                        "type": "disk",
                        "level": level,
                        "message": f"磁盘 {partition.mountpoint} 使用率过高: {usage.percent}%",
                        "mountpoint": partition.mountpoint,
                        "value": usage.percent
                    }
                    self.alerts.append(alert)
                    disk_alerts.append(alert)
            except:
                # 如果出错，跳过
                pass
        
        return disk_alerts
    
    def run_check(self):
        """
        执行所有检查
        
        返回值:
            dict: 检查结果
        """
        # 清空告警列表
        self.alerts = []
        
        # 执行各项检查
        cpu = self.check_cpu()
        memory = self.check_memory()
        disk = self.check_disk()
        
        # 返回检查结果
        return {
            "timestamp": datetime.now().isoformat(),
            "cpu": cpu,
            "memory": memory,
            "alerts": self.alerts
        }
    
    def get_report(self):
        """
        获取监控报告
        
        返回值:
            str: 监控报告
        """
        # 执行检查
        result = self.run_check()
        
        # 生成报告
        report = f"""
系统监控报告
====================
时间: {result['timestamp']}
CPU使用率: {result['cpu']}%
内存使用率: {result['memory']}%

告警信息:
"""
        # 添加告警信息
        if result['alerts']:
            for alert in result['alerts']:
                report += f"  [{alert['level'].upper()}] {alert['message']}\n"
        else:
            report += "  无告警\n"
        
        return report

# 创建监控实例并生成报告
if HAS_PSUTIL:
    # 创建监控实例，设置告警阈值
    monitor = SystemMonitor(cpu_threshold=70, memory_threshold=80)
    # 打印报告
    print(monitor.get_report())

# ==================== 10. 综合巡检函数 ====================
print("\n【10. 综合巡检】")

def system_health_check():
    """
    系统健康检查
    
    返回值:
        dict: 健康检查报告
    """
    # 创建报告字典
    report = {
        "timestamp": datetime.now().isoformat(),
        "system": get_system_info(),        # 系统信息
        "cpu": get_cpu_info(),              # CPU信息
        "memory": get_memory_info(),        # 内存信息
        "disk": get_disk_info(),            # 磁盘信息
        "network": get_network_info(),      # 网络信息
        "ports": scan_common_ports(),       # 端口信息
        "status": "healthy",               # 系统状态
        "issues": []                       # 问题列表
    }
    
    # 检查各项指标
    if HAS_PSUTIL:
        # 检查CPU使用率
        if report["cpu"].get("usage_percent", 0) > 90:
            report["issues"].append("CPU使用率过高")
            report["status"] = "warning"
        
        # 检查内存使用率
        if report["memory"].get("percent", 0) > 90:
            report["issues"].append("内存使用率过高")
            report["status"] = "warning"
        
        # 检查磁盘使用率
        for disk in report["disk"]:
            if disk.get("percent", 0) > 90:
                report["issues"].append(f"磁盘 {disk.get('mountpoint')} 使用率过高")
                report["status"] = "warning"
    
    return report

# 执行健康检查
health = system_health_check()

# 打印健康检查结果
print(f"系统状态: {health['status']}")
if health['issues']:
    print(f"问题: {', '.join(health['issues'])}")
else:
    print("系统运行正常")

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. psutil是Python运维必备库,跨平台监控系统资源
   - 支持Windows、Linux、MacOS等多种操作系统
   - 提供丰富的系统信息和资源使用情况

2. CPU监控: 使用率、核心数、频率
   - 物理核心 vs 逻辑核心（超线程）
   - 各核心使用率分析
   - CPU频率监控

3. 内存监控: 总量、已用、可用、交换分区
   - 内存使用率计算
   - 交换分区使用情况
   - 内存不足的影响

4. 磁盘监控: 分区、使用率、IO统计
   - 磁盘空间使用情况
   - 文件系统类型
   - 磁盘IO性能

5. 网络监控: 流量、连接数、接口信息
   - 网络流量统计
   - 网络接口配置
   - 网络连接状态

6. 进程监控: 进程列表、资源占用
   - 按内存/CPU排序
   - 进程查找功能
   - 资源使用分析

7. 端口检测: 服务可用性检查
   - 常用服务端口扫描
   - 服务状态检测
   - 网络服务监控

SRE常用场景:
- 服务器巡检脚本: 定期检查服务器状态
- 监控告警系统: 实时监控并发送告警
- 自动化运维平台: 集成到更大的运维系统中
- 资源使用分析: 分析系统资源使用趋势
- 容量规划: 根据资源使用情况进行容量规划

练习建议:
- 写一个定时监控脚本,每分钟采集一次数据
- 实现告警通知功能(邮件/Webhook)
- 将监控数据保存到文件或数据库
- 编写自定义监控指标
- 集成到Prometheus等监控系统
""")
