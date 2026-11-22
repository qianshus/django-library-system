"""
MySQL 数据库初始化管理命令
用法：python manage.py init_mysql
会自动连接到 MySQL 服务器并创建指定数据库（utf8mb4 字符集）
"""
import os
import sys
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = '自动创建 MySQL 数据库（utf8mb4 字符集，支持 Emoji 和中文）'

    def add_arguments(self, parser):
        parser.add_argument(
            '--drop', action='store_true',
            help='如果数据库已存在则先删除再重建（⚠️ 会丢失数据）'
        )

    def handle(self, *args, **options):
        # 读取 settings 中的 MySQL 配置
        try:
            import MySQLdb
        except ImportError:
            raise CommandError(
                '未安装 mysqlclient，请先执行：\n'
                '  pip install mysqlclient\n'
                '若 Windows 安装失败，可改用：pip install pymysql 并在 library_system/__init__.py 启用 pymysql'
            )

        db_settings = {
            'host': os.environ.get('DB_HOST', '127.0.0.1'),
            'port': int(os.environ.get('DB_PORT', 3306)),
            'user': os.environ.get('DB_USER', 'root'),
            'password': os.environ.get('DB_PASSWORD', '123456'),
            'charset': 'utf8mb4',
        }
        db_name = os.environ.get('DB_NAME', 'library_system')
        drop = options['drop']

        self.stdout.write(self.style.MIGRATE_LABEL('=' * 60))
        self.stdout.write(f'连接 MySQL: {db_settings["user"]}@{db_settings["host"]}:{db_settings["port"]}')
        self.stdout.write(self.style.MIGRATE_LABEL('=' * 60))

        try:
            conn = MySQLdb.connect(**db_settings)
            cursor = conn.cursor()
        except Exception as e:
            raise CommandError(f'连接 MySQL 失败，请检查服务是否启动、账号密码是否正确：\n{e}')

        # 检查数据库是否存在
        cursor.execute(f"SHOW DATABASES LIKE '{db_name}'")
        exists = cursor.fetchone() is not None

        if exists and drop:
            self.stdout.write(self.style.WARNING(f'数据库 `{db_name}` 已存在，--drop 选项开启，正在删除...'))
            cursor.execute(f'DROP DATABASE `{db_name}`')
            self.stdout.write(self.style.SUCCESS(f'✓ 已删除数据库 `{db_name}`'))
            exists = False

        if not exists:
            cursor.execute(
                f'CREATE DATABASE `{db_name}` '
                f'DEFAULT CHARACTER SET utf8mb4 '
                f'DEFAULT COLLATE utf8mb4_unicode_ci;'
            )
            self.stdout.write(self.style.SUCCESS(f'✓ 已创建数据库 `{db_name}`（字符集 utf8mb4）'))
        else:
            self.stdout.write(self.style.WARNING(f'数据库 `{db_name}` 已存在，跳过创建'))

        cursor.close()
        conn.close()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('MySQL 初始化完成！接下来可以执行：'))
        self.stdout.write('  python manage.py migrate')
        self.stdout.write('  python manage.py init_data')
        self.stdout.write('  python manage.py runserver')
