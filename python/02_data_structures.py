#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Python数据结构 - SRE运维必备

本文件介绍Python的数据结构，包括列表、字典、集合、元组，以及列表推导式、字典推导式等。
这些数据结构在SRE运维中非常重要，用于管理服务器配置、处理监控数据等。

使用方法：
    python 02_data_structures.py

运行后会显示各个数据结构的示例和操作方法。
"""

# ============================================================
# Python数据结构 - SRE运维必备
# ============================================================
# 学习目标: 掌握列表、字典、集合等数据结构,用于处理服务器配置、监控数据等
# 运行方式: python 02_data_structures.py
# ============================================================

# 打印标题
print("=" * 60)
print("Python数据结构 - SRE运维必备")
print("=" * 60)

# ==================== 1. 列表(List) ====================
print("\n【1. 列表 - 服务器列表管理】")

# 创建一个服务器列表
servers = ["web-01", "web-02", "db-01", "cache-01"]
print(f"服务器列表: {servers}")

# 基本操作
print(f"\n基本操作:")
print(f"  第一个服务器: {servers[0]}")  # 索引访问，从0开始
print(f"  最后一个服务器: {servers[-1]}")  # 负数索引表示从末尾开始
print(f"  服务器数量: {len(servers)}")  # 获取列表长度

# 添加元素
servers.append("web-03")  # 在末尾添加
print(f"\n添加服务器后: {servers}")

# 插入元素
servers.insert(2, "lb-01")  # 在指定位置插入
print(f"插入负载均衡器后: {servers}")

# 移除元素
removed = servers.pop()  # 移除并返回最后一个元素
print(f"移除最后一个({removed})后: {servers}")

# 切片操作
print(f"\n切片操作:")
print(f"  前3个: {servers[:3]}")  # 从开始到索引2
print(f"  后2个: {servers[-2:]}")  # 从倒数第2个到末尾
print(f"  中间2个: {servers[1:3]}")  # 从索引1到索引2

# 遍历列表
print(f"\n遍历服务器:")
# enumerate函数返回索引和值，start=1表示索引从1开始
for i, server in enumerate(servers, 1):
    print(f"  {i}. {server}")

# ==================== 2. 字典(Dict) ====================
print("\n【2. 字典 - 服务器配置管理】")

# 创建服务器配置字典
server_config = {
    "name": "web-server-01",     # 键: 值
    "ip": "192.168.1.100",
    "port": 8080,
    "cpu_cores": 4,
    "memory_gb": 16,
    "disk_gb": 500,
    "status": "running"
}

# 遍历字典
print(f"服务器配置:")
for key, value in server_config.items():
    print(f"  {key}: {value}")

# 访问字典值
print(f"\n访问配置:")
print(f"  服务器名称: {server_config['name']}")  # 使用键访问
print(f"  IP地址: {server_config.get('ip')}")  # 使用get方法访问
# get方法可以设置默认值，当键不存在时返回默认值
print(f"  不存在的键(默认值): {server_config.get('os', 'CentOS 7')}")

# 更新字典
server_config["os"] = "CentOS 7"  # 添加新键值对
server_config["status"] = "maintenance"  # 修改现有值
print(f"\n更新后: {server_config}")

# 嵌套字典
servers_dict = {
    "web-01": {"ip": "192.168.1.10", "role": "web", "status": "running"},
    "web-02": {"ip": "192.168.1.11", "role": "web", "status": "running"},
    "db-01": {"ip": "192.168.1.20", "role": "database", "status": "running"},
    "cache-01": {"ip": "192.168.1.30", "role": "cache", "status": "stopped"},
}

# 遍历嵌套字典
print(f"\n服务器字典:")
for name, info in servers_dict.items():
    print(f"  {name}: {info['ip']} ({info['role']}) - {info['status']}")

# ==================== 3. 集合(Set) ====================
print("\n【3. 集合 - 去重和集合运算】")

# 创建集合
running_servers = {"web-01", "web-02", "db-01"}
alert_servers = {"web-02", "db-01", "cache-01"}

print(f"运行中的服务器: {running_servers}")
print(f"告警的服务器: {alert_servers}")

# 集合运算
print(f"\n集合运算:")
print(f"  交集(同时运行和告警): {running_servers & alert_servers}")  # 交集
print(f"  并集(所有涉及的服务器): {running_servers | alert_servers}")  # 并集
print(f"  差集(运行但未告警): {running_servers - alert_servers}")  # 差集

# 去重
ports = [80, 443, 8080, 80, 443, 3306, 8080]  # 包含重复值的列表
unique_ports = set(ports)  # 转换为集合，自动去重
print(f"\n端口去重: {ports} -> {unique_ports}")

# ==================== 4. 元组(Tuple) ====================
print("\n【4. 元组 - 不可变序列】")

# 创建元组
server_endpoint = ("192.168.1.100", 8080)  # 元组使用圆括号
print(f"服务器端点: {server_endpoint}")
print(f"IP: {server_endpoint[0]}, Port: {server_endpoint[1]}")  # 索引访问

# 元组解包
ip, port = server_endpoint  # 将元组的值赋给变量
print(f"解包: ip={ip}, port={port}")

# 元组列表
server_specs = [
    ("web-01", 4, 8),    # 每个元素是一个元组
    ("web-02", 4, 8),
    ("db-01", 8, 32),
]

# 遍历元组列表
print(f"\n服务器规格:")
for name, cpu, mem in server_specs:  # 直接解包元组
    print(f"  {name}: {cpu}核 {mem}GB")

# ==================== 5. 列表推导式 ====================
print("\n【5. 列表推导式 - 数据处理利器】")

# CPU使用率列表
cpu_usages = [45, 78, 92, 55, 88, 35, 95]

# 使用列表推导式过滤高CPU使用率
high_cpu = [cpu for cpu in cpu_usages if cpu > 80]  # 条件过滤
print(f"高CPU使用率(>80%): {high_cpu}")

# 使用列表推导式生成状态列表
cpu_status = ["告警" if cpu > 80 else "正常" for cpu in cpu_usages]  # 条件表达式
print(f"CPU状态: {cpu_status}")

# 使用列表推导式生成URL列表
servers = ["web-01", "web-02", "db-01", "cache-01"]
server_urls = [f"http://{s}:8080/health" for s in servers]  # 字符串格式化
print(f"健康检查URL: {server_urls}")

# 从字典列表中提取值
metrics = [
    {"name": "cpu", "value": 75},
    {"name": "memory", "value": 60},
    {"name": "disk", "value": 85},
]
metric_names = [m["name"] for m in metrics]  # 提取字典中的值
print(f"指标名称: {metric_names}")

# ==================== 6. 字典推导式 ====================
print("\n【6. 字典推导式】")

# 使用字典推导式生成服务器IP映射
server_list = ["web-01", "web-02", "db-01"]
# 为每个服务器分配IP地址
server_ips = {s: f"192.168.1.{10+i}" for i, s in enumerate(server_list)}
print(f"服务器IP映射: {server_ips}")

# 从元组列表生成字典
raw_metrics = [("cpu", 75), ("memory", 60), ("disk", 85)]
metrics_dict = {k: v for k, v in raw_metrics}
print(f"指标字典: {metrics_dict}")

# 使用条件过滤生成字典
alert_metrics = {k: v for k, v in raw_metrics if v > 70}  # 只包含值大于70的
print(f"告警指标(>70): {alert_metrics}")

# ==================== 7. 嵌套数据结构 ====================
print("\n【7. 嵌套数据结构 - 复杂配置管理】")

# 嵌套字典和列表
infrastructure = {
    "production": {  # 环境
        "web": [  # 服务
            {"name": "web-prod-01", "ip": "10.0.1.10", "status": "running"},
            {"name": "web-prod-02", "ip": "10.0.1.11", "status": "running"},
        ],
        "database": [
            {"name": "db-prod-01", "ip": "10.0.2.10", "status": "running"},
        ]
    },
    "staging": {
        "web": [
            {"name": "web-staging-01", "ip": "10.1.1.10", "status": "running"},
        ],
        "database": [
            {"name": "db-staging-01", "ip": "10.1.2.10", "status": "stopped"},
        ]
    }
}

# 遍历嵌套结构
print("基础设施配置:")
for env, services in infrastructure.items():
    print(f"\n环境: {env}")
    for service, servers in services.items():
        print(f"  {service}:")
        for server in servers:
            print(f"    - {server['name']} ({server['ip']}): {server['status']}")

# ==================== 8. 实用示例 ====================
print("\n【8. 实用示例 - 监控数据处理】")

# 监控数据
monitoring_data = [
    {"server": "web-01", "cpu": 45, "memory": 60, "disk": 70, "status": "ok"},
    {"server": "web-02", "cpu": 85, "memory": 90, "disk": 75, "status": "warning"},
    {"server": "db-01", "cpu": 30, "memory": 50, "disk": 95, "status": "critical"},
    {"server": "cache-01", "cpu": 55, "memory": 65, "disk": 40, "status": "ok"},
]

# 分析监控数据的函数
def analyze_monitoring_data(data):
    """
    分析监控数据
    
    参数:
        data: 监控数据列表，每个元素是包含服务器信息的字典
    
    返回值:
        dict: 分析结果，包含统计信息
    """
    # 初始化结果字典
    result = {
        "total": len(data),
        "ok": 0,
        "warning": 0,
        "critical": 0,
        "avg_cpu": 0,
        "avg_memory": 0,
        "avg_disk": 0,
        "high_disk_servers": []
    }
    
    # 遍历数据进行分析
    for item in data:
        # 统计状态
        result[item["status"]] += 1
        # 累加使用率
        result["avg_cpu"] += item["cpu"]
        result["avg_memory"] += item["memory"]
        result["avg_disk"] += item["disk"]
        
        # 记录高磁盘使用率的服务器
        if item["disk"] > 80:
            result["high_disk_servers"].append(item["server"])
    
    # 计算平均值
    result["avg_cpu"] = round(result["avg_cpu"] / result["total"], 2)
    result["avg_memory"] = round(result["avg_memory"] / result["total"], 2)
    result["avg_disk"] = round(result["avg_disk"] / result["total"], 2)
    
    return result

# 调用函数分析数据
analysis = analyze_monitoring_data(monitoring_data)
print("监控数据分析:")
print(f"  总服务器数: {analysis['total']}")
print(f"  状态分布: 正常={analysis['ok']}, 警告={analysis['warning']}, 严重={analysis['critical']}")
print(f"  平均使用率: CPU={analysis['avg_cpu']}%, 内存={analysis['avg_memory']}%, 磁盘={analysis['avg_disk']}%")
print(f"  磁盘告警服务器: {analysis['high_disk_servers']}")

# 过滤高负载服务器的函数
def filter_servers(data, cpu_threshold=80, memory_threshold=80):
    """
    过滤出高负载服务器
    
    参数:
        data: 监控数据列表
        cpu_threshold: CPU阈值
        memory_threshold: 内存阈值
    
    返回值:
        list: 高负载服务器列表
    """
    # 使用列表推导式过滤
    return [
        {
            "server": item["server"],
            "cpu": item["cpu"],
            "memory": item["memory"]
        }
        for item in data
        if item["cpu"] > cpu_threshold or item["memory"] > memory_threshold
    ]

# 调用函数过滤高负载服务器
high_load = filter_servers(monitoring_data)
print(f"\n高负载服务器: {high_load}")

# ==================== 9. 数据结构转换 ====================
print("\n【9. 数据结构转换】")

# 服务器信息列表
server_list = [
    ("web-01", "192.168.1.10", 8080),
    ("web-02", "192.168.1.11", 8080),
    ("db-01", "192.168.1.20", 3306),
]

# 列表转字典
server_dict = {name: {"ip": ip, "port": port} for name, ip, port in server_list}
print(f"列表转字典: {server_dict}")

# 从列表中提取数据
names = [item[0] for item in server_list]  # 提取第一个元素（服务器名称）
ips = [item[1] for item in server_list]   # 提取第二个元素（IP地址）
print(f"提取名称: {names}")
print(f"提取IP: {ips}")

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. 列表(List): 有序可变,用于存储服务器列表、日志行等
   - 支持索引访问、添加、删除、切片等操作
   - 适合存储需要顺序访问的数据集

2. 字典(Dict): 键值对,用于存储服务器配置、监控指标
   - 通过键快速访问值
   - 适合存储需要通过标识符查找的数据

3. 集合(Set): 无序不重复,用于去重、集合运算
   - 自动去重
   - 支持交集、并集、差集等操作

4. 元组(Tuple): 不可变,用于存储固定配置(IP+端口)
   - 不可修改，更安全
   - 适合存储不需要修改的数据

5. 列表推导式: 快速生成和处理列表数据
   - 简洁高效
   - 适合数据过滤和转换

6. 字典推导式: 快速生成字典
   - 简洁的字典创建方式
   - 支持条件过滤

7. 嵌套结构: 处理复杂的多层级配置
   - 字典和列表可以相互嵌套
   - 适合表示复杂的配置结构

SRE常用场景:
- 服务器列表管理 -> 列表
- 配置文件解析 -> 字典
- 去重IP/端口 -> 集合
- 监控数据处理 -> 列表推导式
- 多环境配置 -> 嵌套字典

练习建议:
- 创建一个包含多个环境的服务器配置字典
- 使用列表推导式过滤出特定状态的服务器
- 实现一个简单的监控数据分析函数
""")
