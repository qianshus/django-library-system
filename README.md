# 📚 基于 Django 的在线图书管理系统（纯手动启动版）

一个功能完整的图书管理系统，采用 Django 4.2 LTS + Bootstrap 5 开发，支持用户借阅归还、图书增删改查、分类管理、逾期提示等功能。

**本版本移除所有自动脚本，提供纯手动操作步骤，每一步命令明确可见。**

---

## 🚀 快速开始（SQLite 版本，零配置，5分钟跑通）

如果你暂时不想安装 MySQL，可先用内置 SQLite 数据库启动体验，无需任何数据库配置。

### 步骤 1：解压项目
将压缩包解压到本地任意目录，打开**命令提示符（Windows）**或**终端（Mac/Linux）**，进入项目根目录（包含 `manage.py` 的文件夹）：

```bash
cd 解压后的路径/django-library-system
```

### 步骤 2：创建虚拟环境（推荐，避免污染全局Python）

**Windows：**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux：**
```bash
python3 -m venv venv
source venv/bin/activate
```

激活成功后，命令行前面会出现 `(venv)` 标识。

> 如果提示"python不是内部命令"，请先安装 Python 3.8+ 并勾选"Add Python to PATH"。

### 步骤 3：安装基础依赖
```bash
pip install -r requirements.txt
```
> 注：requirements.txt 中的 mysqlclient 安装失败不影响 SQLite 模式使用，可忽略报错。如果安装太慢可加上清华源参数：`-i https://pypi.tuna.tsinghua.edu.cn/simple`

### 步骤 4：切换到 SQLite 数据库
打开项目根目录下的 `.env.example` 文件，复制一份重命名为 `.env`，修改第一行为：
```ini
DB_ENGINE=sqlite
```
其余配置可全部留空。

### 步骤 5：生成数据库迁移文件
```bash
python manage.py makemigrations
```
正常输出：`Migrations for 'books': books/migrations/0001_initial.py`

### 步骤 6：执行数据库建表
```bash
python manage.py migrate
```
看到 `Applying books.0001_initial... OK` 即建表成功。

### 步骤 7：导入测试数据（包含16本图书、8个分类、5个测试账号）
```bash
python manage.py init_data
```
输出 `✅ 测试数据初始化完成！` 即成功。

### 步骤 8：启动开发服务器
```bash
python manage.py runserver
```

看到 `Starting development server at http://127.0.0.1:8000/` 即启动成功，浏览器打开该地址即可访问。

---

## 🐬 MySQL 完整部署步骤

如果需要使用 MySQL 生产级数据库，请按以下步骤操作：

### 前置条件
- 已安装 MySQL 5.7+ 或 8.0+，服务已启动
- 已知 MySQL root 账号密码（或有建库权限的账号）

### 步骤 1 - 3 同上（解压 → 虚拟环境 → 安装依赖）

安装 MySQL 驱动（任选一种，推荐第一种）：
```bash
# 方式1：mysqlclient（官方推荐，性能最好）
pip install mysqlclient

# 方式2：如果Windows安装mysqlclient失败，改用pymysql
pip install pymysql
# 然后打开 library_system/__init__.py，把 USE_PYMYSQL = False 改成 True
```

### 步骤 4：配置数据库连接
复制 `.env.example` 为 `.env`，修改以下配置为你的MySQL信息：
```ini
DB_ENGINE=mysql
DB_NAME=library_system        # 数据库名，可自定义
DB_USER=root                  # 你的MySQL用户名
DB_PASSWORD=123456            # 你的MySQL密码
DB_HOST=127.0.0.1             # 数据库地址，本地默认127.0.0.1
DB_PORT=3306                  # MySQL端口，默认3306
SECRET_KEY=your-secret-key-here  # 生产环境请修改为随机字符串
DEBUG=True                    # 生产环境改为False
```

### 步骤 5：创建数据库
项目提供了一键建库命令，自动创建utf8mb4编码的数据库：
```bash
# 普通建库（如果已存在会跳过）
python manage.py init_mysql

# 如果需要删库重建（会清空所有数据！）
python manage.py init_mysql --drop
```
看到 `✅ 数据库 'library_system' 创建成功，字符集: utf8mb4` 即成功。

> 如果建库失败，也可以手动在MySQL中执行：
> ```sql
> CREATE DATABASE library_system DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
> ```

### 步骤 6：执行数据库迁移建表
```bash
python manage.py makemigrations
python manage.py migrate
```

### 步骤 7：导入测试数据
```bash
python manage.py init_data
```

### 步骤 8：（可选）创建超级管理员账号
如果init_data没有创建成功，可手动创建：
```bash
python manage.py createsuperuser
```
按提示输入用户名、邮箱、密码即可。

### 步骤 9：启动服务器
```bash
python manage.py runserver
```
访问 http://127.0.0.1:8000

---

## 🔑 测试账号

| 角色 | 用户名 | 密码 | 权限 |
|------|--------|------|------|
| 管理员 | admin | admin123 | 增删图书、管理分类、查看所有借阅 |
| 普通用户 | testuser | test123 | 浏览、借阅、归还、查看个人记录 |
| 普通用户 | reader1 / reader2 / reader3 | reader123 | 同上 |

Django 后台管理地址：http://127.0.0.1:8000/admin （用admin账号登录）

---

## ✨ 功能清单

### 用户功能
- 用户注册、登录、退出、个人信息修改
- 图书浏览：卡片式展示，搜索（书名/作者/ISBN）、分类筛选
- 图书详情页：完整信息展示，借阅选择日期
- 借阅图书：自动扣库存，限制重复借阅
- 归还图书：一键归还，自动恢复库存，逾期提示
- 我的借阅：借阅中/已归还分类查看，逾期自动标红
- 首页统计：馆藏数量、最新入库、热门分类

### 管理员功能
- 图书增删改查（带表单校验）
- 分类管理（新增/删除分类）
- 全部借阅记录查看
- Django Admin 完整后台管理

---

## 📂 项目结构

```
django-library-system/
├── manage.py                    # Django命令行入口
├── requirements.txt             # Python依赖
├── .env.example                 # 环境变量配置模板
├── .gitignore                   # Git忽略配置
├── README.md                    # 本文件
├── MySQL部署说明.md             # MySQL详细部署+生产部署指南
├── library_system/              # 项目配置目录
│   ├── __init__.py              # MySQL兼容配置
│   ├── settings.py              # 全局配置（数据库、模板、静态文件等）
│   ├── urls.py                  # 全局路由
│   └── wsgi.py                  # WSGI部署入口
└── books/                       # 图书管理应用
    ├── models.py                # 数据模型（Category/Book/Borrow）
    ├── forms.py                 # 表单定义
    ├── views.py                 # 视图函数
    ├── urls.py                  # 应用路由
    ├── admin.py                 # 后台注册
    ├── apps.py                  # 应用配置
    ├── management/commands/
    │   ├── init_data.py         # 测试数据初始化命令
    │   └── init_mysql.py        # MySQL建库命令
    ├── migrations/              # 数据库迁移文件
    ├── static/css/style.css     # 自定义样式
    └── templates/               # HTML模板
        ├── base.html            # 基础模板（导航/页脚）
        ├── books/               # 业务页面
        └── registration/        # 登录注册页面
```

---

## ❓ 常见问题

### 1. pip 安装依赖很慢怎么办？
使用国内清华镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2. Windows 安装 mysqlclient 报错怎么办？
方案1：去 https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient 下载对应Python版本的whl包，手动安装：
```bash
pip install mysqlclient‑2.2.4‑cp311‑cp311‑win_amd64.whl
```
方案2：改用 pymysql，打开 `library_system/__init__.py` 把 `USE_PYMYSQL = False` 改成 `True`。

### 3. 启动提示"端口被占用"怎么办？
更换端口启动：
```bash
python manage.py runserver 8080
```
然后访问 http://127.0.0.1:8080

### 4. 修改了models.py后怎么更新数据库？
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. 想清空数据重新导入怎么办？
SQLite模式：直接删除项目根目录下的 `db.sqlite3` 文件，重新执行 `migrate` 和 `init_data`。
MySQL模式：执行 `python manage.py init_mysql --drop`，再重新迁移导入。

### 6. 生产环境怎么部署？
详见 `MySQL部署说明.md`，包含 Gunicorn + Nginx 部署完整教程。
