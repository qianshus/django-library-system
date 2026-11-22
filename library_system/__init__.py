"""
library_system 包初始化文件
- 默认使用 mysqlclient（MySQLdb）作为 MySQL 驱动
- 若安装 mysqlclient 失败（尤其 Windows），可安装 pymysql 作为替代：
      pip install pymysql
  然后取消下方三行注释即可启用 pymysql 兼容模式
"""

# ====== PyMySQL 兼容模式（Windows 安装 mysqlclient 失败时取消注释） ======
# try:
#     import pymysql
#     pymysql.install_as_MySQLdb()
# except ImportError:
#     pass
