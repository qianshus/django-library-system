from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Book, Category, Borrow
from datetime import date, timedelta


class RegisterForm(UserCreationForm):
    """用户注册表单"""
    email = forms.EmailField(label='邮箱', required=True)
    first_name = forms.CharField(label='姓名', max_length=30, required=False)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'password1', 'password2']
        labels = {
            'username': '用户名',
        }


class BookForm(forms.ModelForm):
    """图书表单"""
    class Meta:
        model = Book
        fields = ['title', 'author', 'isbn', 'publisher', 'publish_date', 'category',
                  'description', 'total_copies', 'price']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control'}),
            'publisher': forms.TextInput(attrs={'class': 'form-control'}),
            'publish_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'total_copies': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': '0.01'}),
        }
        labels = {
            'title': '书名',
            'author': '作者',
            'isbn': 'ISBN编号',
            'publisher': '出版社',
            'publish_date': '出版日期',
            'category': '分类',
            'description': '简介',
            'total_copies': '总册数',
            'price': '价格(元)',
        }

    def clean_isbn(self):
        isbn = self.cleaned_data['isbn']
        if self.instance.pk is None:  # 新增时
            if Book.objects.filter(isbn=isbn).exists():
                raise forms.ValidationError('该ISBN已存在')
        else:  # 编辑时排除自身
            if Book.objects.filter(isbn=isbn).exclude(pk=self.instance.pk).exists():
                raise forms.ValidationError('该ISBN已存在')
        return isbn


class CategoryForm(forms.ModelForm):
    """分类表单"""
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'name': '分类名称',
            'description': '分类描述',
        }


class BorrowForm(forms.ModelForm):
    """借阅表单"""
    class Meta:
        model = Borrow
        fields = ['due_date']
        widgets = {
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
        labels = {
            'due_date': '应还日期',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 默认30天后还书
        self.fields['due_date'].initial = date.today() + timedelta(days=30)

    def clean_due_date(self):
        due_date = self.cleaned_data['due_date']
        if due_date < date.today():
            raise forms.ValidationError('应还日期不能早于今天')
        return due_date
