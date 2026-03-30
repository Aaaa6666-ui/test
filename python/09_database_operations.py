# ============================================================
# Python数据库操作 - SRE数据存储技能
# ============================================================
# 学习目标: 掌握SQLite、MySQL、Redis操作
# 运行方式: python 09_database_operations.py
# 依赖: pip install pymysql redis
# ============================================================

# 导入必要的库
import sqlite3  # SQLite数据库模块
import json     # JSON数据处理
from datetime import datetime  # 日期时间处理
from pathlib import Path      # 文件路径处理

print("=" * 60)
print("Python数据库操作 - SRE数据存储技能")
print("=" * 60)

# 检查pymysql库是否安装（MySQL操作需要）
try:
    import pymysql
    HAS_PYMYSQL = True
    print("✓ pymysql已安装")
except ImportError:
    HAS_PYMYSQL = False
    print("✗ pymysql未安装,请执行: pip install pymysql")

# 检查redis库是否安装（Redis操作需要）
try:
    import redis
    HAS_REDIS = True
    print("✓ redis已安装")
except ImportError:
    HAS_REDIS = False
    print("✗ redis未安装,请执行: pip install redis")

# ==================== 1. SQLite基础 ====================
print("\n【1. SQLite基础操作】")

def sqlite_demo():
    """SQLite演示 - 展示基本的数据库操作"""
    # 定义数据库文件路径
    db_file = 'ops_monitor.db'
    
    # 1. 连接到SQLite数据库（如果文件不存在会自动创建）
    conn = sqlite3.connect(db_file)
    # 创建游标对象，用于执行SQL语句
    cursor = conn.cursor()
    
    # 2. 创建服务器表
    # CREATE TABLE IF NOT EXISTS: 如果表不存在则创建
    # id: 自增主键
    # name: 服务器名称（必填）
    # ip: 服务器IP（必填）
    # status: 服务器状态，默认为'unknown'
    # created_at: 创建时间，默认为当前时间
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS servers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            ip TEXT NOT NULL,
            status TEXT DEFAULT 'unknown',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 3. 创建监控指标表
    # server_id: 外键，关联servers表的id
    # cpu_percent: CPU使用率
    # memory_percent: 内存使用率
    # disk_percent: 磁盘使用率
    # recorded_at: 记录时间
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            server_id INTEGER,
            cpu_percent REAL,
            memory_percent REAL,
            disk_percent REAL,
            recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (server_id) REFERENCES servers(id)
        )
    ''')
    
    # 4. 提交事务（保存更改）
    conn.commit()
    print("✓ 创建表成功")
    
    # 5. 插入服务器数据
    # 使用参数化查询，防止SQL注入
    # ? 是占位符，后面的元组是对应的值
    cursor.execute("INSERT INTO servers (name, ip, status) VALUES (?, ?, ?)",
                   ('web-01', '192.168.1.10', 'running'))
    cursor.execute("INSERT INTO servers (name, ip, status) VALUES (?, ?, ?)",
                   ('web-02', '192.168.1.11', 'running'))
    cursor.execute("INSERT INTO servers (name, ip, status) VALUES (?, ?, ?)",
                   ('db-01', '192.168.1.20', 'running'))
    conn.commit()
    print("✓ 插入服务器数据成功")
    
    # 6. 查询所有服务器
    cursor.execute("SELECT * FROM servers")
    # fetchall() 获取所有结果
    rows = cursor.fetchall()
    print(f"服务器列表: {rows}")
    
    # 7. 更新服务器状态
    cursor.execute("UPDATE servers SET status = ? WHERE name = ?", ('stopped', 'db-01'))
    conn.commit()
    print("✓ 更新服务器状态成功")
    
    # 8. 删除服务器
    cursor.execute("DELETE FROM servers WHERE name = ?", ('web-02',))
    conn.commit()
    print("✓ 删除服务器成功")
    
    # 9. 关闭数据库连接
    conn.close()
    
    # 10. 清理测试数据库文件
    Path(db_file).unlink()
    print("✓ 清理测试数据库")

# 调用SQLite演示函数
sqlite_demo()

# ==================== 2. SQLite封装类 ====================
print("\n【2. SQLite封装类】")

class SQLiteDatabase:
    """SQLite数据库封装类 - 简化数据库操作"""
    
    def __init__(self, db_file='app.db'):
        """初始化数据库连接
        
        Args:
            db_file: 数据库文件路径，默认为'app.db'
        """
        self.db_file = db_file  # 数据库文件路径
        self.conn = None  # 数据库连接对象
    
    def connect(self):
        """连接到SQLite数据库
        
        Returns:
            数据库连接对象
        """
        # 连接到SQLite数据库
        self.conn = sqlite3.connect(self.db_file)
        # 设置行工厂，使查询结果可以通过列名访问
        self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
    
    def execute(self, sql, params=None):
        """执行SQL语句
        
        Args:
            sql: SQL语句
            params: SQL参数（可选）
            
        Returns:
            游标对象
        """
        cursor = self.conn.cursor()
        if params:
            # 执行带参数的SQL
            cursor.execute(sql, params)
        else:
            # 执行不带参数的SQL
            cursor.execute(sql)
        # 提交事务
        self.conn.commit()
        return cursor
    
    def fetchone(self, sql, params=None):
        """查询单条记录
        
        Args:
            sql: SQL查询语句
            params: 查询参数（可选）
            
        Returns:
            字典形式的记录，不存在返回None
        """
        cursor = self.conn.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        # 获取一条记录
        row = cursor.fetchone()
        # 将Row对象转换为字典
        return dict(row) if row else None
    
    def fetchall(self, sql, params=None):
        """查询多条记录
        
        Args:
            sql: SQL查询语句
            params: 查询参数（可选）
            
        Returns:
            字典列表形式的记录
        """
        cursor = self.conn.cursor()
        if params:
            cursor.execute(sql, params)
        else:
            cursor.execute(sql)
        # 获取所有记录并转换为字典列表
        return [dict(row) for row in cursor.fetchall()]
    
    def __enter__(self):
        """进入上下文管理器时调用"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文管理器时调用"""
        self.close()

# 使用上下文管理器（with语句）操作数据库
# 优点：自动处理连接的打开和关闭
with SQLiteDatabase('test.db') as db:
    # 创建告警表
    db.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT,  # 告警级别
            message TEXT,  # 告警消息
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  # 创建时间
        )
    ''')
    
    # 插入告警数据
    db.execute("INSERT INTO alerts (level, message) VALUES (?, ?)", 
               ('warning', 'CPU使用率过高'))
    db.execute("INSERT INTO alerts (level, message) VALUES (?, ?)", 
               ('error', '磁盘空间不足'))
    
    # 查询所有告警，按创建时间倒序
    alerts = db.fetchall("SELECT * FROM alerts ORDER BY created_at DESC")
    print(f"告警列表: {alerts}")

# 清理测试数据库文件
Path('test.db').unlink()

# ==================== 3. MySQL操作 ====================
print("\n【3. MySQL操作】")

if HAS_PYMYSQL:
    class MySQLDatabase:
        """MySQL数据库封装类 - 操作MySQL数据库"""
        
        def __init__(self, host, port, user, password, database):
            """初始化MySQL连接配置
            
            Args:
                host: MySQL主机地址
                port: MySQL端口
                user: 用户名
                password: 密码
                database: 数据库名
            """
            # 连接配置字典
            self.config = {
                'host': host,       # 主机地址
                'port': port,       # 端口
                'user': user,       # 用户名
                'password': password, # 密码
                'database': database, # 数据库名
                'charset': 'utf8mb4'   # 字符集，支持中文
            }
            self.conn = None  # 数据库连接对象
        
        def connect(self):
            """连接到MySQL数据库
            
            Returns:
                数据库连接对象
            """
            # 使用**self.config将字典展开为关键字参数
            self.conn = pymysql.connect(**self.config)
            return self.conn
        
        def close(self):
            """关闭数据库连接"""
            if self.conn:
                self.conn.close()
                self.conn = None
        
        def execute(self, sql, params=None):
            """执行SQL语句
            
            Args:
                sql: SQL语句
                params: SQL参数（可选）
                
            Returns:
                游标对象
            """
            cursor = self.conn.cursor()
            if params:
                # 执行带参数的SQL
                cursor.execute(sql, params)
            else:
                # 执行不带参数的SQL
                cursor.execute(sql)
            # 提交事务
            self.conn.commit()
            return cursor
        
        def fetchone(self, sql, params=None):
            """查询单条记录
            
            Args:
                sql: SQL查询语句
                params: 查询参数（可选）
                
            Returns:
                字典形式的记录，不存在返回None
            """
            # 使用DictCursor使结果以字典形式返回
            cursor = self.conn.cursor(pymysql.cursors.DictCursor)
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchone()
        
        def fetchall(self, sql, params=None):
            """查询多条记录
            
            Args:
                sql: SQL查询语句
                params: 查询参数（可选）
                
            Returns:
                字典列表形式的记录
            """
            # 使用DictCursor使结果以字典形式返回
            cursor = self.conn.cursor(pymysql.cursors.DictCursor)
            if params:
                cursor.execute(sql, params)
            else:
                cursor.execute(sql)
            return cursor.fetchall()
        
        def __enter__(self):
            """进入上下文管理器时调用"""
            self.connect()
            return self
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            """退出上下文管理器时调用"""
            self.close()
    
    print("""
MySQL使用示例:

# 创建MySQL数据库连接对象
db = MySQLDatabase(
    host='localhost',     # MySQL主机地址
    port=3306,            # MySQL默认端口
    user='root',           # 用户名
    password='password',   # 密码
    database='ops_platform' # 数据库名
)

# 使用上下文管理器操作数据库
with db:
    # 查询运行中的服务器
    # %s 是MySQL的参数占位符
    servers = db.fetchall("SELECT * FROM servers WHERE status = %s", ('running',))
    
    # 插入告警数据
    db.execute("INSERT INTO alerts (level, message) VALUES (%s, %s)", 
               ('error', '服务异常'))
""")

# ==================== 4. Redis操作 ====================
print("\n【4. Redis操作】")

if HAS_REDIS:
    class RedisClient:
        """Redis客户端封装类 - 操作Redis数据库"""
        
        def __init__(self, host='localhost', port=6379, db=0, password=None):
            """初始化Redis客户端
            
            Args:
                host: Redis主机地址，默认为'localhost'
                port: Redis端口，默认为6379
                db: 数据库编号，默认为0
                password: 密码，默认为None
            """
            # 创建Redis客户端连接
            self.client = redis.Redis(
                host=host,           # 主机地址
                port=port,           # 端口
                db=db,              # 数据库编号
                password=password,   # 密码
                decode_responses=True  # 自动解码为字符串
            )
        
        def set(self, key, value, ex=None):
            """设置键值对
            
            Args:
                key: 键名
                value: 值（支持字符串、字典、列表）
                ex: 过期时间（秒），默认为None
                
            Returns:
                bool: 操作是否成功
            """
            # 如果值是字典或列表，转换为JSON字符串
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            # 设置键值，可选设置过期时间
            return self.client.set(key, value, ex=ex)
        
        def get(self, key, default=None):
            """获取值
            
            Args:
                key: 键名
                default: 默认值，当键不存在时返回
                
            Returns:
                存储的值（如果是JSON会自动解析）
            """
            value = self.client.get(key)
            if value is None:
                return default
            try:
                # 尝试解析JSON
                return json.loads(value)
            except:
                # 解析失败，返回原始字符串
                return value
        
        def delete(self, key):
            """删除键
            
            Args:
                key: 键名
                
            Returns:
                int: 删除的键数量
            """
            return self.client.delete(key)
        
        def exists(self, key):
            """检查键是否存在
            
            Args:
                key: 键名
                
            Returns:
                bool: 键是否存在
            """
            return self.client.exists(key)
        
        def expire(self, key, seconds):
            """设置键的过期时间
            
            Args:
                key: 键名
                seconds: 过期时间（秒）
                
            Returns:
                bool: 操作是否成功
            """
            return self.client.expire(key, seconds)
        
        def ttl(self, key):
            """获取键的剩余过期时间
            
            Args:
                key: 键名
                
            Returns:
                int: 剩余过期时间（秒），-1表示永不过期，-2表示键不存在
            """
            return self.client.ttl(key)
        
        def incr(self, key):
            """自增操作
            
            Args:
                key: 键名
                
            Returns:
                int: 自增后的值
            """
            return self.client.incr(key)
        
        def decr(self, key):
            """自减操作
            
            Args:
                key: 键名
                
            Returns:
                int: 自减后的值
            """
            return self.client.decr(key)
        
        def lpush(self, key, value):
            """列表左侧插入元素
            
            Args:
                key: 列表键名
                value: 要插入的值
                
            Returns:
                int: 列表长度
            """
            return self.client.lpush(key, value)
        
        def rpop(self, key):
            """列表右侧弹出元素
            
            Args:
                key: 列表键名
                
            Returns:
                弹出的元素
            """
            return self.client.rpop(key)
        
        def lrange(self, key, start=0, end=-1):
            """获取列表范围
            
            Args:
                key: 列表键名
                start: 起始索引，默认为0
                end: 结束索引，默认为-1（表示最后一个元素）
                
            Returns:
                列表元素列表
            """
            return self.client.lrange(key, start, end)
        
        def hset(self, name, key, value):
            """设置哈希表字段
            
            Args:
                name: 哈希表名称
                key: 字段名
                value: 字段值
                
            Returns:
                int: 1表示新字段，0表示更新字段
            """
            return self.client.hset(name, key, value)
        
        def hget(self, name, key):
            """获取哈希表字段
            
            Args:
                name: 哈希表名称
                key: 字段名
                
            Returns:
                字段值
            """
            return self.client.hget(name, key)
        
        def hgetall(self, name):
            """获取哈希表所有字段
            
            Args:
                name: 哈希表名称
                
            Returns:
                字典形式的所有字段和值
            """
            return self.client.hgetall(name)
    
    print("""
Redis使用示例:

# 创建Redis客户端
redis = RedisClient(host='localhost', port=6379)

# 1. 字符串操作（存储服务器状态，1小时过期）
redis.set('server:web-01:status', 'running', ex=3600)
status = redis.get('server:web-01:status')

# 2. 计数器（API请求计数）
redis.incr('api:request:count')

# 3. 列表操作（消息队列）
redis.lpush('task:queue', json.dumps({'task': 'backup'}))  # 左侧入队
task = redis.rpop('task:queue')  # 右侧出队

# 4. 哈希操作（存储服务器详细信息）
redis.hset('server:web-01', 'ip', '192.168.1.10')
redis.hset('server:web-01', 'status', 'running')
info = redis.hgetall('server:web-01')  # 获取所有字段
""")

# ==================== 5. 数据模型类 ====================
print("\n【5. 数据模型类】")

class ServerModel:
    """服务器数据模型类 - 封装服务器相关的数据库操作"""
    
    def __init__(self, db):
        """初始化数据模型
        
        Args:
            db: 数据库连接对象（SQLiteDatabase或MySQLDatabase）
        """
        self.db = db  # 数据库连接对象
        self.table = 'servers'  # 表名
    
    def create_table(self):
        """创建服务器表"""
        # 构建创建表的SQL语句
        sql = f'''
            CREATE TABLE IF NOT EXISTS {self.table} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,  # 自增主键
                name TEXT UNIQUE NOT NULL,  # 服务器名称（唯一，必填）
                ip TEXT NOT NULL,  # IP地址（必填）
                port INTEGER DEFAULT 80,  # 端口，默认为80
                status TEXT DEFAULT 'unknown',  # 状态，默认为'unknown'
                cpu_cores INTEGER,  # CPU核心数
                memory_gb INTEGER,  # 内存大小（GB）
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  # 创建时间
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  # 更新时间
            )
        '''
        # 执行SQL
        self.db.execute(sql)
    
    def insert(self, server):
        """插入服务器数据
        
        Args:
            server: 服务器信息字典
        """
        # 构建插入SQL
        sql = f'''
            INSERT INTO {self.table} (name, ip, port, status, cpu_cores, memory_gb)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        # 执行插入操作
        # 使用server.get()获取可选字段，设置默认值
        self.db.execute(sql, (
            server['name'],  # 服务器名称（必填）
            server['ip'],  # IP地址（必填）
            server.get('port', 80),  # 端口，默认为80
            server.get('status', 'unknown'),  # 状态，默认为'unknown'
            server.get('cpu_cores'),  # CPU核心数（可选）
            server.get('memory_gb')  # 内存大小（可选）
        ))
    
    def find_by_name(self, name):
        """根据名称查询服务器
        
        Args:
            name: 服务器名称
            
        Returns:
            服务器信息字典，不存在返回None
        """
        return self.db.fetchone(f"SELECT * FROM {self.table} WHERE name = ?", (name,))
    
    def find_all(self, status=None):
        """查询所有服务器
        
        Args:
            status: 状态过滤（可选）
            
        Returns:
            服务器信息列表
        """
        if status:
            # 按状态过滤
            return self.db.fetchall(f"SELECT * FROM {self.table} WHERE status = ?", (status,))
        # 查询所有
        return self.db.fetchall(f"SELECT * FROM {self.table}")
    
    def update_status(self, name, status):
        """更新服务器状态
        
        Args:
            name: 服务器名称
            status: 新状态
        """
        # 构建更新SQL
        sql = f"UPDATE {self.table} SET status = ?, updated_at = ? WHERE name = ?"
        # 执行更新，同时更新时间戳
        self.db.execute(sql, (status, datetime.now().isoformat(), name))
    
    def delete(self, name):
        """删除服务器
        
        Args:
            name: 服务器名称
        """
        self.db.execute(f"DELETE FROM {self.table} WHERE name = ?", (name,))

# 使用示例
with SQLiteDatabase('servers.db') as db:
    # 创建服务器模型实例
    model = ServerModel(db)
    # 创建服务器表
    model.create_table()
    
    # 插入服务器数据
    model.insert({'name': 'web-01', 'ip': '192.168.1.10', 'port': 8080})
    model.insert({'name': 'db-01', 'ip': '192.168.1.20', 'port': 3306})
    
    # 查询所有服务器
    servers = model.find_all()
    print(f"服务器列表: {[s['name'] for s in servers]}")
    
    # 更新服务器状态
    model.update_status('web-01', 'stopped')
    # 查询单个服务器
    server = model.find_by_name('web-01')
    print(f"web-01状态: {server['status']}")

# 清理测试数据库
Path('servers.db').unlink()

# ==================== 6. 连接池 ====================
print("\n【6. 数据库连接池】")

if HAS_PYMYSQL:
    # 导入队列模块，用于实现连接池
    from queue import Queue
    
    class ConnectionPool:
        """简单数据库连接池 - 管理数据库连接"""
        
        def __init__(self, create_conn, max_size=10):
            """初始化连接池
            
            Args:
                create_conn: 创建连接的函数
                max_size: 连接池最大连接数，默认为10
            """
            self.create_conn = create_conn  # 创建连接的函数
            self.max_size = max_size  # 最大连接数
            # 创建队列用于存储连接
            self.pool = Queue(max_size)
            
            # 预创建连接并放入队列
            for _ in range(max_size):
                self.pool.put(create_conn())
        
        def get(self):
            """从连接池获取连接
            
            Returns:
                数据库连接对象
            """
            # 从队列中获取连接（如果队列为空会阻塞）
            return self.pool.get()
        
        def put(self, conn):
            """将连接归还到连接池
            
            Args:
                conn: 数据库连接对象
            """
            # 将连接放回队列
            self.pool.put(conn)
        
        def __enter__(self):
            """进入上下文管理器时获取连接"""
            return self.get()
        
        def __exit__(self, exc_type, exc_val, exc_tb):
            """退出上下文管理器时（这里未实现自动归还，需要手动调用put）"""
            pass
    
    print("""
连接池使用示例:

# 1. 定义创建连接的函数
def create_mysql_conn():
    return pymysql.connect(
        host='localhost',     # 主机地址
        user='root',          # 用户名
        password='password',  # 密码
        database='ops'        # 数据库名
    )

# 2. 创建连接池，最大连接数为10
pool = ConnectionPool(create_mysql_conn, max_size=10)

# 3. 使用连接
conn = pool.get()
try:
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM servers")
    # 处理结果...
finally:
    # 4. 归还连接到池
    pool.put(conn)

# 为什么使用连接池？
# 1. 避免频繁创建和关闭连接，提高性能
# 2. 控制并发连接数，防止数据库过载
# 3. 统一管理连接的生命周期
""")

# ==================== 7. 数据迁移 ====================
print("\n【7. 数据迁移】")

MIGRATION_EXAMPLE = """
数据迁移脚本示例:

# 第一个迁移文件: 创建服务器表
-- migrations/001_create_servers.sql
CREATE TABLE servers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 自增主键
    name TEXT NOT NULL,  -- 服务器名称（必填）
    ip TEXT NOT NULL,  -- IP地址（必填）
    status TEXT DEFAULT 'unknown',  -- 状态，默认为'unknown'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- 创建时间
);

# 第二个迁移文件: 创建监控指标表
-- migrations/002_add_metrics_table.sql
CREATE TABLE metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,  -- 自增主键
    server_id INTEGER,  -- 服务器ID（外键）
    cpu_percent REAL,  -- CPU使用率
    memory_percent REAL,  -- 内存使用率
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- 记录时间
    FOREIGN KEY (server_id) REFERENCES servers(id)  -- 外键约束
);

Python迁移管理函数:

def run_migrations(db):
    """执行数据迁移"""
    # 迁移文件目录
    migrations_dir = Path('migrations')
    # 遍历并按文件名排序（确保按顺序执行）
    for sql_file in sorted(migrations_dir.glob('*.sql')):
        # 读取迁移文件内容
        with open(sql_file) as f:
            db.execute(f.read())
        # 打印执行信息
        print(f"执行迁移: {sql_file.name}")

# 数据迁移的好处:
# 1. 版本控制: 记录数据库结构的变更历史
# 2. 环境一致性: 确保所有环境的数据库结构一致
# 3. 回滚能力: 出现问题时可以回滚到之前的版本
# 4. 团队协作: 多人开发时避免数据库结构冲突
"""

print(MIGRATION_EXAMPLE)

# ==================== 总结 ====================
print("\n" + "=" * 60)
print("【本节要点】")
print("=" * 60)
print("""
1. SQLite适合轻量级应用和测试
2. MySQL适合生产环境关系型数据存储
3. Redis适合缓存、会话、队列等场景
4. 使用连接池管理数据库连接
5. 数据模型类封装业务逻辑
6. 迁移脚本管理数据库变更

SRE常用场景:
- 监控数据存储
- 配置信息管理
- 告警记录存储
- 会话管理(Redis)
- 消息队列(Redis)
- 缓存层(Redis)

练习建议:
- 设计一个监控数据存储方案
- 实现数据的增删改查API
- 使用Redis实现简单的消息队列
""")
