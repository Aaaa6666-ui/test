#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Python文件操作 - SRE运维必备

本文件介绍Python的文件操作相关功能，包括基础文件读写、路径操作、JSON配置文件处理、目录遍历、日志分析、文件搜索和备份等。
这些功能在SRE运维工作中非常重要，用于处理配置文件、分析日志、管理文件等。

使用方法：
    python 03_file_operations.py

运行后会显示各个文件操作的示例和结果。
"""

# 导入必要的模块
import os          # 操作系统相关功能
import json        # JSON文件处理
import shutil      # 高级文件操作
from pathlib import Path  # 现代路径操作
from datetime import datetime, timedelta  # 日期时间处理

# 打印标题
print("=" * 60)
print("Python文件操作 - SRE运维必备")
print("=" * 60)

# ==================== 1. 基础文件读写 ====================
print("\n【1. 基础文件读写】")

# 写入日志文件的函数
def write_log(file_path, content):
    """
    写入日志文件
    
    参数:
        file_path: 文件路径
        content: 要写入的内容
    """
    # 使用with语句自动管理文件句柄，避免资源泄漏
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✓ 写入文件: {file_path}")

# 读取文件内容的函数
def read_file(file_path):
    """
    读取文件内容
    
    参数:
        file_path: 文件路径
    
    返回值:
        str: 文件内容
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

# 追加日志的函数
def append_log(file_path, content):
    """
    追加日志
    
    参数:
        file_path: 文件路径
        content: 要追加的内容
    """
    # 'a'模式表示追加内容
    with open(file_path, 'a', encoding='utf-8') as f:
        f.write(content)

# 测试文件读写
# 测试文件路径
test_file = "test_server.log"
# 写入初始内容
write_log(test_file, "2024-01-15 10:00:00 INFO Server started\n")
# 追加内容
append_log(test_file, "2024-01-15 10:00:05 INFO Database connected\n")
append_log(test_file, "2024-01-15 10:00:10 ERROR Connection timeout\n")

# 读取并打印文件内容
print(f"文件内容:\n{read_file(test_file)}")

# 逐行读取文件
print("逐行读取:")
with open(test_file, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f, 1):  # enumerate从1开始计数
        print(f"  {i}: {line.strip()}")

# 删除测试文件
os.remove(test_file)

# ==================== 2. pathlib路径操作 ====================
print("\n【2. pathlib - 现代化路径操作】")

# 创建Path对象
base_dir = Path(".")  # 当前目录
print(f"当前目录: {base_dir.absolute()}")  # 打印绝对路径
print(f"用户目录: {Path.home()}")  # 打印用户主目录

# 路径拼接
log_path = Path("logs") / "app" / "2024" / "app.log"
print(f"拼接路径: {log_path}")

# 创建目录
test_dir = Path("test_ops_dir")
test_dir.mkdir(parents=True, exist_ok=True)  # parents=True表示创建父目录
print(f"✓ 创建目录: {test_dir}")

# 创建文件并写入内容
test_file = test_dir / "config.txt"
test_file.write_text("配置内容", encoding='utf-8')  # Path对象的方法
print(f"✓ 创建文件: {test_file}")

# 文件属性检查
print(f"文件存在: {test_file.exists()}")  # 检查文件是否存在
print(f"是文件: {test_file.is_file()}")  # 检查是否是文件
print(f"是目录: {test_dir.is_dir()}")  # 检查是否是目录
print(f"文件大小: {test_file.stat().st_size} 字节")  # 获取文件大小
print(f"修改时间: {datetime.fromtimestamp(test_file.stat().st_mtime)}")  # 获取修改时间

# 删除目录（递归删除）
shutil.rmtree(test_dir)
print(f"✓ 删除目录: {test_dir}")

# ==================== 3. JSON配置文件 ====================
print("\n【3. JSON配置文件处理】")

# 保存JSON配置的函数
def save_config(file_path, config):
    """
    保存JSON配置
    
    参数:
        file_path: 配置文件路径
        config: 配置字典
    """
    with open(file_path, 'w', encoding='utf-8') as f:
        # ensure_ascii=False确保中文正常显示，indent=2美化格式
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"✓ 保存配置: {file_path}")

# 加载JSON配置的函数
def load_config(file_path):
    """
    加载JSON配置
    
    参数:
        file_path: 配置文件路径
    
    返回值:
        dict: 配置字典
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# 测试配置文件处理
config_file = "server_config.json"
# 示例配置
server_config = {
    "app_name": "运维监控平台",
    "version": "1.0.0",
    "servers": [
        {"name": "web-01", "ip": "192.168.1.10", "port": 8080},
        {"name": "web-02", "ip": "192.168.1.11", "port": 8080},
        {"name": "db-01", "ip": "192.168.1.20", "port": 3306}
    ],
    "monitoring": {
        "interval": 60,  # 监控间隔（秒）
        "cpu_threshold": 80,  # CPU阈值（%）
        "memory_threshold": 85,  # 内存阈值（%）
        "disk_threshold": 90  # 磁盘阈值（%）
    },
    "alerts": {
        "email": "admin@example.com",
        "webhook": "https://oapi.dingtalk.com/robot/send?access_token=xxx"
    }
}

# 保存配置
save_config(config_file, server_config)

# 加载配置
loaded_config = load_config(config_file)
# 访问配置
print(f"应用名称: {loaded_config['app_name']}")
print(f"监控间隔: {loaded_config['monitoring']['interval']}秒")
print(f"服务器列表: {[s['name'] for s in loaded_config['servers']]}")

# 修改配置
loaded_config['monitoring']['interval'] = 30  # 改为30秒
# 保存修改后的配置
save_config(config_file, loaded_config)

# 删除配置文件
os.remove(config_file)

# ==================== 4. 目录遍历 ====================
print("\n【4. 目录遍历】")

# 列出目录下文件的函数
def list_files(directory, pattern="*"):
    """
    列出目录下所有文件
    
    参数:
        directory: 目录路径
        pattern: 文件名模式，如 "*.py"
    
    返回值:
        list: 文件名列表
    """
    path = Path(directory)
    files = list(path.glob(pattern))  # 使用glob匹配文件
    return [f.name for f in files if f.is_file()]  # 只返回文件

# 遍历目录树的函数
def walk_directory(directory, max_depth=2):
    """
    遍历目录树
    
    参数:
        directory: 目录路径
        max_depth: 最大深度
    """
    # os.walk会递归遍历目录
    for root, dirs, files in os.walk(directory):
        # 计算当前深度
        depth = root[len(str(directory)):].count(os.sep)
        if depth >= max_depth:
            continue
        
        # 打印目录
        indent = "  " * depth
        print(f"{indent}📁 {os.path.basename(root) or root}/")
        
        # 打印文件
        sub_indent = "  " * (depth + 1)
        for file in files[:5]:  # 只显示前5个文件
            if not file.startswith('__'):  # 跳过__pycache__等文件
                print(f"{sub_indent}📄 {file}")

# 测试目录遍历
print("当前目录文件:")
for f in list_files(".", "*.py")[:5]:  # 只显示前5个Python文件
    print(f"  {f}")

# ==================== 5. 日志文件分析 ====================
print("\n【5. 日志文件分析】")

# 分析日志文件的函数
def analyze_log_file(file_path):
    """
    分析日志文件
    
    参数:
        file_path: 日志文件路径
    
    返回值:
        dict: 分析结果
    """
    # 初始化结果字典
    result = {
        "total_lines": 0,  # 总行数
        "levels": {"INFO": 0, "WARNING": 0, "ERROR": 0, "DEBUG": 0},  # 级别统计
        "errors": []  # 错误日志列表
    }
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            result["total_lines"] += 1  # 统计行数
            
            # 统计各级别日志
            for level in result["levels"]:
                if f" {level} " in line:  # 检查日志级别
                    result["levels"][level] += 1
                    if level == "ERROR":  # 记录错误日志
                        result["errors"].append(line.strip())
    
    return result

# 测试日志分析
log_file = "app_test.log"
# 示例日志内容
log_content = """2024-01-15 10:00:00 INFO  Application started
2024-01-15 10:00:01 INFO  Loading configuration
2024-01-15 10:00:02 INFO  Connecting to database
2024-01-15 10:00:03 ERROR Database connection failed
2024-01-15 10:00:04 WARNING Retrying connection
2024-01-15 10:00:05 INFO  Database connected
2024-01-15 10:00:10 INFO  Server listening on port 8080
2024-01-15 10:01:00 WARNING High memory usage: 85%
2024-01-15 10:02:00 ERROR Out of memory
2024-01-15 10:02:01 INFO  Server restarted
"""

# 写入测试日志
Path(log_file).write_text(log_content, encoding='utf-8')

# 分析日志
analysis = analyze_log_file(log_file)
print(f"日志分析结果:")
print(f"  总行数: {analysis['total_lines']}")
print(f"  级别分布: {analysis['levels']}")
print(f"  错误日志:")
for err in analysis["errors"]:
    print(f"    - {err}")

# 删除测试文件
os.remove(log_file)

# ==================== 6. 文件搜索和过滤 ====================
print("\n【6. 文件搜索和过滤】")

# 搜索文件的函数
def find_files(directory, pattern="*.py"):
    """
    搜索文件
    
    参数:
        directory: 目录路径
        pattern: 文件模式
    
    返回值:
        list: 文件路径列表
    """
    path = Path(directory)
    return list(path.glob(pattern))

# 查找旧文件的函数
def find_old_files(directory, days=7, pattern="*.log"):
    """
    查找N天前的文件
    
    参数:
        directory: 目录路径
        days: 天数
        pattern: 文件模式
    
    返回值:
        list: 旧文件列表
    """
    path = Path(directory)
    cutoff = datetime.now() - timedelta(days=days)  # 计算截止时间
    old_files = []
    
    for f in path.glob(pattern):
        # 获取文件修改时间
        mtime = datetime.fromtimestamp(f.stat().st_mtime)
        if mtime < cutoff:  # 如果修改时间早于截止时间
            old_files.append(f)
    
    return old_files

# 查找大文件的函数
def find_large_files(directory, size_mb=10):
    """
    查找大文件
    
    参数:
        directory: 目录路径
        size_mb: 最小文件大小（MB）
    
    返回值:
        list: 大文件列表，每个元素是(文件路径, 大小MB)
    """
    path = Path(directory)
    large_files = []
    
    for f in path.rglob("*"):  # rglob递归搜索
        if f.is_file():
            # 计算文件大小（MB）
            size_mb_actual = f.stat().st_size / (1024 * 1024)
            if size_mb_actual > size_mb:  # 如果大于指定大小
                large_files.append((f, size_mb_actual))
    
    return large_files

# ==================== 7. 文件复制和备份 ====================
print("\n【7. 文件复制和备份】")

# 备份文件的函数
def backup_file(file_path, backup_dir="backup"):
    """
    备份文件
    
    参数:
        file_path: 源文件路径
        backup_dir: 备份目录
    
    返回值:
        Path: 备份文件路径
    """
    source = Path(file_path)
    if not source.exists():
        print(f"文件不存在: {file_path}")
        return None
    
    # 创建备份目录
    backup_path = Path(backup_dir)
    backup_path.mkdir(exist_ok=True)
    
    # 生成带时间戳的备份文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_file = backup_path / f"{source.stem}_{timestamp}{source.suffix}"
    
    # 复制文件（保留元数据）
    shutil.copy2(source, backup_file)
    print(f"✓ 备份文件: {backup_file}")
    return backup_file

# 测试文件备份
test_file = "test_backup.txt"
Path(test_file).write_text("测试内容", encoding='utf-8')

# 执行备份
backup_file(test_file)

# 清理
shutil.rmtree("backup")
os.remove(test_file)

# ==================== 8. 配置文件管理类 ====================
print("\n【8. 配置文件管理类】")

class ConfigManager:
    """配置文件管理器
    
    提供配置文件的加载、保存、获取、设置等功能
    支持通过点号分隔的路径访问嵌套配置
    """
    
    def __init__(self, config_file="config.json"):
        """
        初始化配置管理器
        
        参数:
            config_file: 配置文件路径
        """
        self.config_file = Path(config_file)
        self.config = self._load()  # 加载配置
    
    def _load(self):
        """
        加载配置
        
        返回值:
            dict: 配置字典
        """
        if self.config_file.exists():
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}  # 如果文件不存在，返回空字典
    
    def save(self):
        """
        保存配置到文件
        """
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)
    
    def get(self, key, default=None):
        """
        获取配置值
        
        参数:
            key: 配置键，支持点号分隔的路径，如 "server.host"
            default: 默认值
        
        返回值:
            配置值或默认值
        """
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default
    
    def set(self, key, value):
        """
        设置配置值
        
        参数:
            key: 配置键，支持点号分隔的路径
            value: 配置值
        """
        keys = key.split('.')
        config = self.config
        # 遍历键路径，创建不存在的层级
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        # 设置最终值
        config[keys[-1]] = value
    
    def update(self, data):
        """
        批量更新配置
        
        参数:
            data: 要更新的配置字典
        """
        def deep_update(base, update):
            """深度更新字典"""
            for key, value in update.items():
                if isinstance(value, dict) and key in base:
                    deep_update(base[key], value)
                else:
                    base[key] = value
        
        deep_update(self.config, data)

# 测试配置管理类
config_mgr = ConfigManager("test_config.json")
# 设置配置
config_mgr.set("server.host", "192.168.1.100")
config_mgr.set("server.port", 8080)
config_mgr.set("monitoring.enabled", True)
# 保存配置
config_mgr.save()

# 获取配置
print(f"server.host: {config_mgr.get('server.host')}")
print(f"server.port: {config_mgr.get('server.port')}")
print(f"monitoring.enabled: {config_mgr.get('monitoring.enabled')}")

# 删除测试文件
os.remove("test_config.json")

# ==================== 9. 实用工具函数 ====================
print("\n【9. 实用工具函数】")

# 格式化文件大小的函数
def get_file_size_str(size_bytes):
    """
    格式化文件大小
    
    参数:
        size_bytes: 字节数
    
    返回值:
        str: 格式化后的大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} PB"

# 确保目录存在的函数
def ensure_dir(path):
    """
    确保目录存在
    
    参数:
        path: 目录路径
    
    返回值:
        Path: 目录路径对象
    """
    Path(path).mkdir(parents=True, exist_ok=True)
    return Path(path)

# 安全写入文件的函数
def safe_write(filepath, content):
    """
    安全写入文件(原子操作)
    
    参数:
        filepath: 文件路径
        content: 内容
    
    返回值:
        Path: 文件路径对象
    """
    filepath = Path(filepath)
    temp_path = filepath.with_suffix('.tmp')  # 创建临时文件
    
    # 先写入临时文件
    temp_path.write_text(content, encoding='utf-8')
    # 原子性重命名，保证文件写入的完整性
    temp_path.rename(filepath)
    
    return filepath

# 清理旧文件的函数
def clean_old_files(directory, days=7, pattern="*.log", dry_run=True):
    """
    清理旧文件
    
    参数:
        directory: 目录路径
        days: 天数
        pattern: 文件模式
        dry_run: 是否模拟运行
    
    返回值:
        list: 清理的文件列表
    """
    path = Path(directory)
    cutoff = datetime.now() - timedelta(days=days)
    cleaned = []
    
    for f in path.glob(pattern):
        mtime = datetime.fromtimestamp(f.stat().st_mtime)
        if mtime < cutoff:
            cleaned.append((f, mtime))
            if not dry_run:
                f.unlink()  # 删除文件
    
    return cleaned

# 测试文件大小格式化
print(f"文件大小格式化: {get_file_size_str(1024*1024*100)}")  # 100MB

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. 使用 with 语句自动管理文件句柄
   - 避免资源泄漏
   - 自动处理文件关闭

2. 使用 pathlib.Path 替代 os.path (更现代化)
   - 面向对象的路径操作
   - 更简洁的API
   - 跨平台兼容

3. JSON是运维配置文件的首选格式
   - 易于读写和解析
   - 支持复杂的数据结构
   - 广泛支持各种语言

4. 日志分析是SRE日常重要工作
   - 快速定位问题
   - 监控系统健康状态
   - 生成分析报告

5. 定期清理旧日志文件释放磁盘空间
   - 避免磁盘空间耗尽
   - 提高系统性能

6. 重要配置文件要备份
   - 防止配置丢失
   - 方便回滚

SRE常用场景:
- 读取服务器配置文件 -> JSON
- 分析应用日志 -> 逐行读取+正则匹配
- 清理过期日志 -> 按时间筛选删除
- 备份配置文件 -> shutil.copy
- 遍历日志目录 -> os.walk / pathlib.glob

练习建议:
- 写一个日志分析脚本,统计ERROR数量
- 实现配置文件的读取、修改、保存
- 编写一个自动清理7天前日志的脚本
""")
