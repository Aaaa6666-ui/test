# ============================================================
# Python基础语法 - SRE运维入门
# ============================================================
# 学习目标: 掌握Python基本语法,为后续运维脚本开发打基础
# 运行方式: python 01_basics.py
# ============================================================

print("=" * 60)
print("Python基础语法 - SRE运维入门")
print("=" * 60)

# ==================== 1. 变量和数据类型 ====================
print("\n【1. 变量和数据类型】")

server_name = "web-server-01"
server_ip = "192.168.1.100"
server_port = 8080
cpu_usage = 75.5
is_running = True

print(f"服务器名称: {server_name}")
print(f"服务器IP: {server_ip}")
print(f"端口: {server_port}")
print(f"CPU使用率: {cpu_usage}%")
print(f"运行状态: {is_running}")

print(f"\n数据类型:")
print(f"  server_name 类型: {type(server_name)}")
print(f"  server_port 类型: {type(server_port)}")
print(f"  cpu_usage 类型: {type(cpu_usage)}")
print(f"  is_running 类型: {type(is_running)}")

# ==================== 2. 字符串操作 ====================
print("\n【2. 字符串操作】")

log_line = "2024-01-15 10:30:45 ERROR Database connection failed"

print(f"原始日志: {log_line}")
print(f"转大写: {log_line.upper()}")
print(f"转小写: {log_line.lower()}")
print(f"包含ERROR: {'ERROR' in log_line}")
print(f"分割: {log_line.split()}")
print(f"替换: {log_line.replace('ERROR', 'WARNING')}")

f_string = f"服务器 {server_name}({server_ip}) CPU使用率 {cpu_usage}%"
print(f"f-string格式化: {f_string}")

# ==================== 3. 条件语句 ====================
print("\n【3. 条件语句】")

def check_cpu_usage(cpu_percent):
    """检查CPU使用率"""
    if cpu_percent >= 90:
        return "严重告警"
    elif cpu_percent >= 80:
        return "警告"
    elif cpu_percent >= 60:
        return "注意"
    else:
        return "正常"

cpu_values = [45, 65, 85, 95]
for cpu in cpu_values:
    status = check_cpu_usage(cpu)
    print(f"CPU {cpu}%: {status}")

# ==================== 4. 循环语句 ====================
print("\n【4. 循环语句】")

servers = ["web-01", "web-02", "db-01", "cache-01"]
print("服务器列表:")
for i, server in enumerate(servers, 1):
    print(f"  {i}. {server}")

print("\nwhile循环示例:")
count = 3
while count > 0:
    print(f"  倒计时: {count}")
    count -= 1

print("\nrange循环:")
for i in range(1, 6):
    print(f"  第{i}次检查")

# ==================== 5. 函数定义 ====================
print("\n【5. 函数定义】")

def get_server_info(name, ip, port=80, status="running"):
    """获取服务器信息"""
    return {
        "name": name,
        "ip": ip,
        "port": port,
        "status": status
    }

def calculate_usage(used, total):
    """计算使用率"""
    if total == 0:
        return 0
    return round((used / total) * 100, 2)

info = get_server_info("app-server", "192.168.1.50", 8080)
print(f"服务器信息: {info}")

usage = calculate_usage(8, 16)
print(f"内存使用率: {usage}%")

# ==================== 6. 异常处理 ====================
print("\n【6. 异常处理】")

def safe_divide(a, b):
    """安全除法"""
    try:
        result = a / b
        return result
    except ZeroDivisionError:
        print("错误: 除数不能为0")
        return None
    except TypeError:
        print("错误: 参数类型错误")
        return None
    finally:
        pass

print(f"10 / 2 = {safe_divide(10, 2)}")
print(f"10 / 0 = {safe_divide(10, 0)}")

def read_config(filepath):
    """安全读取配置文件"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"配置文件不存在: {filepath}")
        return None
    except PermissionError:
        print(f"无权限读取: {filepath}")
        return None

# ==================== 7. 模块导入 ====================
print("\n【7. 模块导入】")

import os
import sys
from datetime import datetime, timedelta

print(f"当前目录: {os.getcwd()}")
print(f"Python版本: {sys.version}")
print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"明天: {(datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')}")

# ==================== 8. 常用内置函数 ====================
print("\n【8. 常用内置函数】")

numbers = [10, 20, 30, 40, 50]
print(f"列表: {numbers}")
print(f"求和: {sum(numbers)}")
print(f"最大值: {max(numbers)}")
print(f"最小值: {min(numbers)}")
print(f"长度: {len(numbers)}")
print(f"排序: {sorted([50, 10, 30, 20, 40])}")

text = "hello world"
print(f"字符串: {text}")
print(f"首字母大写: {text.title()}")

# ==================== 9. 实用示例 ====================
print("\n【9. 实用示例 - 服务器状态检查】")

def check_server_status(name, cpu, memory, disk):
    """检查服务器状态并返回报告"""
    status_list = []
    
    if cpu > 80:
        status_list.append(f"CPU告警: {cpu}%")
    if memory > 85:
        status_list.append(f"内存告警: {memory}%")
    if disk > 90:
        status_list.append(f"磁盘告警: {disk}%")
    
    if not status_list:
        return f"[正常] {name} - 所有指标正常"
    else:
        return f"[告警] {name} - " + ", ".join(status_list)

servers_status = [
    {"name": "web-01", "cpu": 45, "memory": 60, "disk": 70},
    {"name": "web-02", "cpu": 85, "memory": 90, "disk": 75},
    {"name": "db-01", "cpu": 30, "memory": 50, "disk": 95},
]

print("服务器状态报告:")
for server in servers_status:
    report = check_server_status(
        server["name"],
        server["cpu"],
        server["memory"],
        server["disk"]
    )
    print(f"  {report}")

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. 变量命名要有意义,如 server_name, cpu_usage
2. 使用 f-string 格式化字符串,更清晰易读
3. 条件语句用于判断状态(正常/告警/严重)
4. 循环用于批量处理服务器/配置
5. 函数封装重复逻辑,提高代码复用
6. 异常处理保证脚本健壮性
7. 模块导入扩展功能

练习建议:
- 修改服务器状态检查的阈值
- 添加更多检查项(如网络、进程)
- 尝试将结果写入文件
""")
