# MySQL 部署详细指南

本文档讲解如何将 Django 图书管理系统部署到 MySQL 数据库，以及生产环境部署方案。

---

## 一、本地 MySQL 部署（开发环境）

### 1. 安装 MySQL

**Windows：**
- 下载 MySQL Installer：https://dev.mysql.com/downloads/installer/
- 选择 Server Only 或 Full 安装，设置 root 密码（默认建议123456，方便本地测试）
- 安装完成后确保 MySQL 服务已启动（服务名 MySQL80 或 MySQL57）

**Mac：**
```bash
brew install mysql
brew services start mysql
# 首次安装设置root密码
mysql_secure_installation
```

**Linux（Ubuntu/Debian）：**
```bash
sudo apt update
sudo apt install mysql-server
sudo systemctl start mysql
sudo mysql_secure_installation
```

### 2. 创建数据库并授权（也可直接用init_mysql命令自动完成）

登录MySQL：
```bash
mysql -u root -p
```

执行以下SQL：
```sql
-- 创建数据库，utf8mb4支持emoji和全部中文
CREATE DATABASE library_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建专用用户（可选，生产环境推荐不要用root）
CREATE USER 'library_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON library_system.* TO 'library_user'@'localhost';
FLUSH PRIVILEGES;

EXIT;
```

### 3. 配置 .env 文件

复制 `.env.example` 为 `.env`，如果使用专用用户就填对应的用户名密码：
```ini
DB_ENGINE=mysql
DB_NAME=library_system
DB_USER=library_user
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=3306
SECRET_KEY=django-insecure-xxxxxxxxxxxxxxxxx  # 生产环境务必修改为随机字符串
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

### 4. 安装 MySQL 驱动

```bash
# 推荐：mysqlclient 性能最好
pip install mysqlclient

# Windows失败时改用pymysql
pip install pymysql
# 然后修改 library_system/__init__.py 中 USE_PYMYSQL = True
```

### 5. 执行迁移和初始化
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py init_data
```

### 6. 启动验证
```bash
python manage.py runserver
```
访问 http://127.0.0.1:8000，能正常浏览图书、登录借阅即部署成功。

---

## 二、生产环境部署（Linux + Gunicorn + Nginx）

### 1. 服务器准备
```bash
# 安装系统依赖
sudo apt update
sudo apt install python3 python3-pip python3-venv mysql-server nginx git
```

### 2. 拉取代码并配置
```bash
git clone <你的代码仓库地址>
cd django-library-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt gunicorn -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 生产环境 .env 配置
```ini
DB_ENGINE=mysql
DB_NAME=library_system
DB_USER=library_user
DB_PASSWORD=你的强密码
DB_HOST=127.0.0.1
DB_PORT=3306
SECRET_KEY=使用openssl rand -hex 32生成随机字符串
DEBUG=False
ALLOWED_HOSTS=你的域名,服务器公网IP
```

### 4. 初始化数据库
```bash
python manage.py init_mysql
python manage.py migrate
python manage.py init_data
python manage.py collectstatic
```

### 5. 配置 Gunicorn 服务

创建 systemd 服务文件 `/etc/systemd/system/library.service`：
```ini
[Unit]
Description=Django Library System
After=network.target mysql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/path/to/django-library-system
ExecStart=/path/to/django-library-system/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/path/to/django-library-system/library.sock \
    library_system.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl start library
sudo systemctl enable library
```

### 6. 配置 Nginx

创建配置文件 `/etc/nginx/sites-available/library`：
```nginx
server {
    listen 80;
    server_name 你的域名或IP;

    location = /favicon.ico { access_log off; log_not_found off; }
    location /static/ {
        root /path/to/django-library-system;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/path/to/django-library-system/library.sock;
    }
}
```

启用配置：
```bash
sudo ln -s /etc/nginx/sites-available/library /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

完成后访问服务器域名/IP即可使用。

---

## 三、常见错误排查

| 错误提示 | 原因 | 解决方案 |
|---------|------|---------|
| `Access denied for user 'root'@'localhost'` | 数据库密码错误 | 检查 .env 中 DB_PASSWORD 是否正确 |
| `Unknown database 'library_system'` | 数据库未创建 | 执行 `python manage.py init_mysql` 或手动建库 |
| `Can't connect to MySQL server on '127.0.0.1'` | MySQL服务没启动 | Windows启动服务管理器启动MySQL；Linux执行`sudo systemctl start mysql` |
| `ModuleNotFoundError: No module named 'MySQLdb'` | 没装mysqlclient | 执行 `pip install mysqlclient`，或改用pymysql |
| `django.db.utils.OperationalError: (1366, "Incorrect string value")` | 字符集不是utf8mb4 | 删除数据库重新执行init_mysql建库 |
| 启动后样式丢失 | DEBUG=False时静态文件未收集 | 执行 `python manage.py collectstatic`，并正确配置Nginx静态路径 |
