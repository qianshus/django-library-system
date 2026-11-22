from django.db import models
from django.contrib.auth.models import User
from datetime import date


class Category(models.Model):
    """图书分类"""
    name = models.CharField('分类名称', max_length=50, unique=True)
    description = models.TextField('分类描述', blank=True, null=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)

    class Meta:
        verbose_name = '图书分类'
        verbose_name_plural = verbose_name
        ordering = ['name']

    def __str__(self):
        return self.name


class Book(models.Model):
    """图书信息"""
    STATUS_CHOICES = (
        ('available', '可借阅'),
        ('borrowed', '已借出'),
        ('reserved', '已预约'),
    )

    title = models.CharField('书名', max_length=200)
    author = models.CharField('作者', max_length=100)
    isbn = models.CharField('ISBN', max_length=20, unique=True)
    publisher = models.CharField('出版社', max_length=100, blank=True)
    publish_date = models.DateField('出版日期', blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, verbose_name='分类', related_name='books')
    description = models.TextField('图书简介', blank=True, null=True)
    cover = models.ImageField('封面', upload_to='covers/', blank=True, null=True)
    total_copies = models.IntegerField('总册数', default=1)
    available_copies = models.IntegerField('可借册数', default=1)
    price = models.DecimalField('价格', max_digits=8, decimal_places=2, default=0)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField('入库时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        verbose_name = '图书信息'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.author}'

    def update_status(self):
        """根据可借册数更新状态"""
        if self.available_copies <= 0:
            self.status = 'borrowed'
        else:
            self.status = 'available'
        self.save()


class Borrow(models.Model):
    """借阅记录"""
    STATUS_CHOICES = (
        ('borrowing', '借阅中'),
        ('returned', '已归还'),
        ('overdue', '已逾期'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='借阅人', related_name='borrows')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name='图书', related_name='borrows')
    borrow_date = models.DateField('借阅日期', auto_now_add=True)
    due_date = models.DateField('应还日期')
    return_date = models.DateField('实际归还日期', blank=True, null=True)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='borrowing')
    remark = models.TextField('备注', blank=True, null=True)

    class Meta:
        verbose_name = '借阅记录'
        verbose_name_plural = verbose_name
        ordering = ['-borrow_date']

    def __str__(self):
        return f'{self.user.username} - {self.book.title}'

    def is_overdue(self):
        """检查是否逾期"""
        if self.status == 'borrowing' and date.today() > self.due_date:
            return True
        return False

    def days_borrowed(self):
        """借阅天数"""
        if self.return_date:
            return (self.return_date - self.borrow_date).days
        return (date.today() - self.borrow_date).days
