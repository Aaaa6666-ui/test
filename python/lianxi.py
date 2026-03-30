import psutil

# 内存使用率
memory = psutil.virtual_memory()
print("内存使用率:", memory.percent)

# 磁盘使用率
disk = psutil.disk_usage('/')
print("磁盘使用率:", disk.percent)

# 网络状态
net_io = psutil.net_io_counters()
print("网络发送:", net_io.bytes_sent, "bytes")
print("网络接收:", net_io.bytes_recv, "bytes")

# CPU使用率（添加时间间隔）
print("CPU使用率:", psutil.cpu_percent(interval=1))
