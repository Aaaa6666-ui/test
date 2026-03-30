# ============================================================
# Python日志处理 - SRE核心技能
# ============================================================
# 学习目标: 掌握logging模块、日志轮转、日志分析、邮件告警
# 运行方式: python 06_logging_analysis.py
# ============================================================

import os
import re
import json
import logging
import smtplib
from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

print("=" * 60)
print("Python日志处理 - SRE核心技能")
print("=" * 60)

# ==================== 1. logging基础 ====================
print("\n【1. logging基础配置】")

def setup_basic_logger():
    """基础日志配置"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    return logging.getLogger('app')

logger = setup_basic_logger()
logger.info("这是一条INFO日志")
logger.warning("这是一条WARNING日志")
logger.error("这是一条ERROR日志")

# ==================== 2. 日志级别 ====================
print("\n【2. 日志级别】")

LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL
}

print("日志级别(从低到高):")
for name, level in LEVELS.items():
    print(f"  {level}: {name}")

# ==================== 3. 日志格式 ====================
print("\n【3. 日志格式】")

FORMAT_EXAMPLES = {
    "简单格式": '%(message)s',
    "标准格式": '%(asctime)s [%(levelname)s] %(message)s',
    "详细格式": '%(asctime)s [%(levelname)s] %(name)s - %(filename)s:%(lineno)d - %(message)s',
    "JSON格式": '{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
}

for name, fmt in FORMAT_EXAMPLES.items():
    print(f"{name}:")
    print(f"  {fmt}")

# ==================== 4. 文件日志 ====================
print("\n【4. 文件日志】")

def setup_file_logger(log_file='app.log'):
    """配置文件日志"""
    logger = logging.getLogger('file_app')
    logger.setLevel(logging.INFO)
    
    if logger.handlers:
        logger.handlers.clear()
    
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger

file_logger = setup_file_logger()
file_logger.info("写入文件日志测试")
print(f"✓ 日志已写入 app.log")

# ==================== 5. 日志轮转 ====================
print("\n【5. 日志轮转】")

def setup_rotating_logger(log_file='rotating.log', max_bytes=1024*1024, backup_count=5):
    """按大小轮转日志"""
    logger = logging.getLogger('rotating_app')
    logger.setLevel(logging.INFO)
    
    if logger.handlers:
        logger.handlers.clear()
    
    handler = RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger

def setup_timed_rotating_logger(log_file='timed.log', when='midnight', backup_count=7):
    """按时间轮转日志"""
    logger = logging.getLogger('timed_app')
    logger.setLevel(logging.INFO)
    
    if logger.handlers:
        logger.handlers.clear()
    
    handler = TimedRotatingFileHandler(
        log_file,
        when=when,
        backupCount=backup_count,
        encoding='utf-8'
    )
    handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger

print("日志轮转配置:")
print("  按大小: maxBytes=1MB, backupCount=5")
print("  按时间: when='midnight', backupCount=7")
print("  when参数: S(秒), M(分), H(时), D(天), midnight(午夜), W0-W6(周一到周日)")

# ==================== 6. 日志分析 ====================
print("\n【6. 日志分析】")

def create_sample_log():
    """创建示例日志文件"""
    log_content = """2024-01-15 10:00:01 [INFO] Application started
2024-01-15 10:00:02 [INFO] Loading configuration from config.yaml
2024-01-15 10:00:03 [INFO] Connecting to database
2024-01-15 10:00:04 [ERROR] Database connection failed: timeout
2024-01-15 10:00:05 [WARNING] Retrying connection (attempt 1)
2024-01-15 10:00:10 [INFO] Database connected successfully
2024-01-15 10:00:15 [INFO] Server listening on port 8080
2024-01-15 10:01:00 [WARNING] High memory usage: 85%
2024-01-15 10:02:00 [ERROR] Out of memory error
2024-01-15 10:02:01 [INFO] Server restarted
2024-01-15 10:05:00 [INFO] Health check passed
2024-01-15 10:10:00 [ERROR] API request failed: 500 Internal Server Error
2024-01-15 10:10:01 [WARNING] Circuit breaker opened
2024-01-15 10:15:00 [INFO] Health check passed
2024-01-15 10:20:00 [ERROR] Disk space critical: 95% used
"""
    Path('sample.log').write_text(log_content, encoding='utf-8')
    return 'sample.log'

def analyze_log_file(log_file):
    """分析日志文件"""
    result = {
        'total_lines': 0,
        'levels': {'INFO': 0, 'WARNING': 0, 'ERROR': 0, 'DEBUG': 0},
        'errors': [],
        'warnings': [],
        'patterns': {}
    }
    
    pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \[(\w+)\] (.+)'
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for line in f:
            result['total_lines'] += 1
            
            match = re.match(pattern, line.strip())
            if match:
                timestamp, level, message = match.groups()
                
                if level in result['levels']:
                    result['levels'][level] += 1
                
                if level == 'ERROR':
                    result['errors'].append({
                        'timestamp': timestamp,
                        'message': message
                    })
                elif level == 'WARNING':
                    result['warnings'].append({
                        'timestamp': timestamp,
                        'message': message
                    })
    
    return result

log_file = create_sample_log()
analysis = analyze_log_file(log_file)

print(f"日志分析结果:")
print(f"  总行数: {analysis['total_lines']}")
print(f"  级别分布: {analysis['levels']}")
print(f"  错误数: {len(analysis['errors'])}")
print(f"  警告数: {len(analysis['warnings'])}")

if analysis['errors']:
    print(f"\n错误列表:")
    for err in analysis['errors'][:3]:
        print(f"  [{err['timestamp']}] {err['message']}")

# ==================== 7. 日志搜索 ====================
print("\n【7. 日志搜索】")

def search_in_log(log_file, keyword):
    """在日志中搜索关键词"""
    results = []
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if keyword.lower() in line.lower():
                results.append({
                    'line_number': i,
                    'content': line.strip()
                })
    
    return results

def grep_log(log_file, pattern):
    """正则匹配日志"""
    results = []
    regex = re.compile(pattern)
    
    with open(log_file, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f, 1):
            if regex.search(line):
                results.append({
                    'line_number': i,
                    'content': line.strip()
                })
    
    return results

print("搜索 'error':")
results = search_in_log(log_file, 'error')
for r in results[:3]:
    print(f"  行{r['line_number']}: {r['content'][:50]}...")

print("\n正则匹配 'Database.*':")
results = grep_log(log_file, 'Database.*')
for r in results:
    print(f"  行{r['line_number']}: {r['content']}")

# ==================== 8. 结构化日志 ====================
print("\n【8. 结构化日志(JSON)】")

class JSONFormatter(logging.Formatter):
    """JSON格式日志"""
    
    def format(self, record):
        log_obj = {
            'timestamp': self.formatTime(record, self.datefmt),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'file': record.filename,
            'line': record.lineno
        }
        
        if record.exc_info:
            log_obj['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_obj, ensure_ascii=False)

def setup_json_logger(log_file='app.json.log'):
    """配置JSON格式日志"""
    logger = logging.getLogger('json_app')
    logger.setLevel(logging.INFO)
    
    if logger.handlers:
        logger.handlers.clear()
    
    handler = logging.FileHandler(log_file, encoding='utf-8')
    handler.setLevel(logging.INFO)
    handler.setFormatter(JSONFormatter())
    
    logger.addHandler(handler)
    
    return logger

json_logger = setup_json_logger()
json_logger.info("这是一条JSON格式日志")
print("✓ JSON日志已写入 app.json.log")

# ==================== 9. 邮件告警 ====================
print("\n【9. 邮件告警】")

class EmailAlerter:
    """邮件告警器"""
    
    def __init__(self, smtp_server, smtp_port, sender, password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender = sender
        self.password = password
    
    def send_alert(self, to_list, subject, content, html=False):
        """发送告警邮件"""
        if html:
            msg = MIMEMultipart('alternative')
            msg.attach(MIMEText(content, 'html', 'utf-8'))
        else:
            msg = MIMEText(content, 'plain', 'utf-8')
        
        msg['Subject'] = subject
        msg['From'] = self.sender
        msg['To'] = ', '.join(to_list)
        
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender, self.password)
                server.sendmail(self.sender, to_list, msg.as_string())
            return True
        except Exception as e:
            print(f"邮件发送失败: {e}")
            return False

print("""
邮件告警配置示例:

alerter = EmailAlerter(
    smtp_server='smtp.qq.com',
    smtp_port=587,
    sender='your@qq.com',
    password='授权码'
)

alerter.send_alert(
    to_list=['admin@example.com'],
    subject='【告警】服务器异常',
    content='CPU使用率超过90%'
)

常用SMTP配置:
  QQ邮箱: smtp.qq.com:587
  163邮箱: smtp.163.com:587
  Gmail: smtp.gmail.com:587
""")

# ==================== 10. 日志监控告警类 ====================
print("\n【10. 日志监控告警类】")

class LogMonitor:
    """日志监控器"""
    
    def __init__(self, log_file, alert_threshold=5):
        self.log_file = log_file
        self.alert_threshold = alert_threshold
        self.error_count = 0
        self.warning_count = 0
    
    def tail_log(self, lines=10):
        """查看最后N行日志"""
        with open(self.log_file, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            return all_lines[-lines:]
    
    def watch_errors(self, callback=None):
        """监控错误日志"""
        errors = []
        
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if '[ERROR]' in line or '[error]' in line.lower():
                    errors.append(line.strip())
        
        if len(errors) >= self.alert_threshold:
            if callback:
                callback(errors)
        
        return errors
    
    def generate_report(self):
        """生成日志报告"""
        analysis = analyze_log_file(self.log_file)
        
        report = f"""
日志分析报告
====================
文件: {self.log_file}
时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

统计信息:
  总行数: {analysis['total_lines']}
  INFO: {analysis['levels']['INFO']}
  WARNING: {analysis['levels']['WARNING']}
  ERROR: {analysis['levels']['ERROR']}

最近错误:
"""
        for err in analysis['errors'][-5:]:
            report += f"  [{err['timestamp']}] {err['message']}\n"
        
        return report

monitor = LogMonitor(log_file, alert_threshold=3)
print(monitor.generate_report())

# 清理测试文件
for f in ['app.log', 'rotating.log', 'timed.log', 'sample.log', 'app.json.log']:
    if Path(f).exists():
        Path(f).unlink()

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. logging是Python标准库,功能强大
2. 日志级别: DEBUG < INFO < WARNING < ERROR < CRITICAL
3. 日志轮转避免日志文件过大
4. 结构化日志(JSON)便于后续分析
5. 日志分析是故障排查的重要手段
6. 邮件告警实现主动通知

SRE常用场景:
- 应用日志采集和分析
- 错误日志告警
- 日志搜索和过滤
- 日志归档和清理
- 故障根因分析

练习建议:
- 配置一个带轮转的日志系统
- 写一个日志分析脚本,统计ERROR数量
- 实现错误日志自动邮件告警
""")
