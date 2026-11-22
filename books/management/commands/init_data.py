"""
初始化测试数据命令
使用方法: python manage.py init_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from books.models import Category, Book, Borrow
from datetime import date, timedelta
import random


class Command(BaseCommand):
    help = '初始化图书管理系统测试数据'

    def handle(self, *args, **options):
        self.stdout.write('开始初始化数据...\n')

        # 1. 创建用户
        self.stdout.write('-> 创建用户...')
        # 管理员
        admin, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'is_staff': True,
                'is_superuser': True,
                'email': 'admin@library.com',
                'first_name': '管理员'
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('   管理员 admin 创建成功 (密码: admin123)'))
        else:
            self.stdout.write('   管理员 admin 已存在')

        # 普通用户
        test_user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@library.com',
                'first_name': '测试用户'
            }
        )
        if created:
            test_user.set_password('test123')
            test_user.save()
            self.stdout.write(self.style.SUCCESS('   普通用户 testuser 创建成功 (密码: test123)'))
        else:
            self.stdout.write('   普通用户 testuser 已存在')

        # 更多测试用户
        for i in range(1, 4):
            u, created = User.objects.get_or_create(
                username=f'user{i}',
                defaults={
                    'email': f'user{i}@library.com',
                    'first_name': f'读者{i}号'
                }
            )
            if created:
                u.set_password('123456')
                u.save()

        # 2. 创建分类
        self.stdout.write('-> 创建图书分类...')
        categories_data = [
            ('文学小说', '包含中外经典文学、现代小说、散文等文学作品'),
            ('计算机科学', '编程、算法、人工智能、数据库等计算机技术书籍'),
            ('历史传记', '中国历史、世界历史、历史人物传记等'),
            ('经济管理', '经济学、管理学、市场营销、投资理财等'),
            ('科学技术', '自然科学、科普读物、工程技术等'),
            ('哲学心理', '哲学经典、心理学理论与应用等'),
            ('艺术设计', '美术、音乐、设计理论与实践等'),
            ('外语学习', '英语及其他外语学习资料'),
        ]
        categories = {}
        for name, desc in categories_data:
            cat, created = Category.objects.get_or_create(name=name, defaults={'description': desc})
            categories[name] = cat
            if created:
                self.stdout.write(f'   + 分类: {name}')

        # 3. 创建图书
        self.stdout.write('-> 创建图书...')
        books_data = [
            # 文学小说
            ('活着', '余华', '9787506365437', '作家出版社', '2012-08-01', '文学小说',
             '《活着》是余华的代表作，讲述了农村人福贵悲惨的人生遭遇。福贵本是个阔少爷，可他嗜赌如命，终于赌光了家业一贫如洗。', 3, 39.00),
            ('百年孤独', '加西亚·马尔克斯', '9787544253994', '南海出版公司', '2011-06-01', '文学小说',
             '《百年孤独》是魔幻现实主义文学的代表作，描写了布恩迪亚家族七代人的传奇故事，以及加勒比海沿岸小镇马孔多的百年兴衰。', 5, 55.00),
            ('三体', '刘慈欣', '9787536692930', '重庆出版社', '2008-01-01', '文学小说',
             '文化大革命如火如荼进行的同时，军方探寻外星文明的绝秘计划"红岸工程"取得了突破性进展。地球文明向宇宙发出的第一声啼鸣，改变了人类的命运。', 4, 23.00),
            ('红楼梦', '曹雪芹', '9787020002207', '人民文学出版社', '2008-07-01', '文学小说',
             '《红楼梦》是中国古典四大名著之首，以贾宝玉、林黛玉、薛宝钗的爱情婚姻悲剧为主线，展现了封建社会的全景图。', 2, 59.70),
            ('平凡的世界', '路遥', '9787530216781', '北京十月文艺出版社', '2017-05-01', '文学小说',
             '《平凡的世界》是一部全景式地表现中国当代城乡社会生活的长篇小说，以孙少安和孙少平两兄弟为中心，刻画了当时社会各阶层众多普通人的形象。', 3, 68.00),
            # 计算机科学
            ('Python编程：从入门到实践', '埃里克·马瑟斯', '9787115428028', '人民邮电出版社', '2016-07-01', '计算机科学',
             '本书是一本针对所有层次的Python读者而作的Python入门书，全书分两部分：基础知识和项目实践。', 5, 89.00),
            ('深度学习', 'Ian Goodfellow', '9787115461476', '人民邮电出版社', '2017-07-01', '计算机科学',
             '《深度学习》由全球知名的三位专家Ian Goodfellow、Yoshua Bengio和Aaron Courville撰写，是深度学习领域奠基性的经典教材。', 3, 168.00),
            ('算法导论', 'Thomas H.Cormen', '9787111407010', '机械工业出版社', '2013-01-01', '计算机科学',
             '《算法导论》全面覆盖了算法理论的方方面面，是计算机算法领域的经典权威教材。', 2, 128.00),
            ('代码整洁之道', 'Robert C.Martin', '9787115217684', '人民邮电出版社', '2010-01-01', '计算机科学',
             '软件质量，不但依赖于架构及项目管理，而且与代码质量紧密相关。本书提出一种观念：代码质量与其整洁度成正比。', 4, 45.00),
            # 历史传记
            ('人类简史', '尤瓦尔·赫拉利', '9787508647357', '中信出版社', '2014-11-01', '历史传记',
             '从十万年前有生命迹象开始到21世纪资本、科技交织的人类发展史，理清影响人类发展的重大脉络，挖掘人类文化、宗教、法律等产生的根源。', 4, 68.00),
            ('明朝那些事儿', '当年明月', '9787213041631', '浙江人民出版社', '2011-06-01', '历史传记',
             '《明朝那些事儿》主要讲述的是从1344年到1644年这三百年间关于明朝的一些故事，以史料为基础，对明朝十七帝和其他王公权贵进行了全景展示。', 6, 358.00),
            ('史记', '司马迁', '9787101003845', '中华书局', '2011-01-01', '历史传记',
             '《史记》是中国历史上第一部纪传体通史，记载了上至上古传说中的黄帝时代，下至汉武帝太初四年间共3000多年的历史。', 2, 198.00),
            # 经济管理
            ('经济学原理', '曼昆', '9787301208281', '北京大学出版社', '2015-04-01', '经济管理',
             '《经济学原理》是目前国内市场上最受欢迎的经济学入门教材，被称为经济学的入门圣经。', 3, 88.00),
            ('穷查理宝典', '彼得·考夫曼', '9787521705010', '中信出版社', '2019-05-01', '经济管理',
             '《穷查理宝典》收录了查理·芒格最精华的思想和投资智慧，是价值投资者的必读之书。', 3, 98.00),
            # 科学技术
            ('时间简史', '史蒂芬·霍金', '9787535732309', '湖南科学技术出版社', '2010-04-01', '科学技术',
             '《时间简史》是霍金的科普代表作，讲述了关于宇宙本性的最前沿知识，成为全球科学著作的里程碑。', 5, 45.00),
            ('自私的基因', '理查德·道金斯', '9787508641456', '中信出版社', '2012-09-01', '科学技术',
             '《自私的基因》是20世纪最经典的科普著作之一，道金斯在本书中提出了基因中心的进化论观点。', 3, 68.00),
        ]

        books = []
        for title, author, isbn, publisher, pub_date, cat_name, desc, total, price in books_data:
            pub_d = date.fromisoformat(pub_date)
            book, created = Book.objects.get_or_create(
                isbn=isbn,
                defaults={
                    'title': title,
                    'author': author,
                    'publisher': publisher,
                    'publish_date': pub_d,
                    'category': categories[cat_name],
                    'description': desc,
                    'total_copies': total,
                    'available_copies': total,
                    'price': price,
                    'status': 'available',
                }
            )
            if created:
                self.stdout.write(f'   + 图书: 《{title}》')
            books.append(book)

        # 4. 创建一些借阅记录
        self.stdout.write('-> 创建借阅记录...')
        sample_borrows = [
            (test_user, books[2], 10),   # 三体借了10天前，应还20天后
            (test_user, books[5], 25),   # Python，借了25天（接近还书日）
            (admin, books[1], 5),        # 百年孤独
            (admin, books[9], 35),       # 人类简史，逾期5天
        ]
        for user, book, days_ago in sample_borrows:
            borrow_date = date.today() - timedelta(days=days_ago)
            due_date = borrow_date + timedelta(days=30)
            borrow, created = Borrow.objects.get_or_create(
                user=user, book=book, status='borrowing',
                defaults={
                    'borrow_date': borrow_date,
                    'due_date': due_date,
                }
            )
            if created:
                book.available_copies -= 1
                book.update_status()
                self.stdout.write(f'   + 借阅: {user.username} -> 《{book.title}》')

        # 完成
        self.stdout.write('\n' + self.style.SUCCESS('=' * 50))
        self.stdout.write(self.style.SUCCESS('数据初始化完成！'))
        self.stdout.write(self.style.SUCCESS(f'  - 用户数: {User.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - 分类数: {Category.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - 图书数: {Book.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'  - 借阅记录: {Borrow.objects.count()}'))
        self.stdout.write(self.style.SUCCESS('=' * 50))
