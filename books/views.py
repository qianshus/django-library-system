from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q, Count
from django.http import JsonResponse
from datetime import date
from .models import Book, Category, Borrow
from .forms import RegisterForm, BookForm, CategoryForm, BorrowForm


# ==================== 用户认证 ====================
def register(request):
    """用户注册"""
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'欢迎加入，{user.username}！注册成功。')
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})


def user_login(request):
    """用户登录"""
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'欢迎回来，{username}！')
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, '用户名或密码错误')
    return render(request, 'registration/login.html')


def user_logout(request):
    """用户退出"""
    logout(request)
    messages.info(request, '您已安全退出登录')
    return redirect('login')


# ==================== 首页 ====================
def home(request):
    """系统首页/仪表盘"""
    context = {
        'total_books': Book.objects.count(),
        'available_books': Book.objects.filter(status='available').count(),
        'total_categories': Category.objects.count(),
        'total_borrows': Borrow.objects.filter(status='borrowing').count(),
        'new_books': Book.objects.order_by('-created_at')[:6],
        'hot_categories': Category.objects.annotate(book_count=Count('books')).order_by('-book_count')[:5],
    }
    if request.user.is_authenticated:
        context['my_borrows'] = Borrow.objects.filter(user=request.user, status='borrowing')[:5]
    return render(request, 'books/home.html', context)


# ==================== 图书管理 ====================
class BookListView(ListView):
    """图书列表页"""
    model = Book
    template_name = 'books/book_list.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        queryset = Book.objects.select_related('category').all()
        keyword = self.request.GET.get('keyword', '').strip()
        category_id = self.request.GET.get('category', '')
        status = self.request.GET.get('status', '')
        if keyword:
            queryset = queryset.filter(
                Q(title__icontains=keyword) |
                Q(author__icontains=keyword) |
                Q(isbn__icontains=keyword)
            )
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['keyword'] = self.request.GET.get('keyword', '')
        context['selected_category'] = self.request.GET.get('category', '')
        context['selected_status'] = self.request.GET.get('status', '')
        return context


class BookDetailView(DetailView):
    """图书详情页"""
    model = Book
    template_name = 'books/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        book = self.get_object()
        context['borrow_history'] = Borrow.objects.filter(book=book).order_by('-borrow_date')[:10]
        context['borrow_form'] = BorrowForm()
        if self.request.user.is_authenticated:
            context['has_borrowed'] = Borrow.objects.filter(
                user=self.request.user, book=book, status='borrowing'
            ).exists()
        return context


class BookCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """新增图书（管理员）"""
    model = Book
    form_class = BookForm
    template_name = 'books/book_form.html'
    success_url = reverse_lazy('book_list')

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        book = form.save(commit=False)
        book.available_copies = book.total_copies
        book.save()
        messages.success(self.request, f'图书《{book.title}》添加成功！')
        return super().form_valid(form)


class BookUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """编辑图书（管理员）"""
    model = Book
    form_class = BookForm
    template_name = 'books/book_form.html'
    success_url = reverse_lazy('book_list')

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        book = form.save(commit=False)
        # 确保可借册数不超过总册数
        if book.available_copies > book.total_copies:
            book.available_copies = book.total_copies
        book.update_status()
        messages.success(self.request, f'图书《{book.title}》更新成功！')
        return super().form_valid(form)


class BookDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """删除图书（管理员）"""
    model = Book
    success_url = reverse_lazy('book_list')

    def test_func(self):
        return self.request.user.is_staff

    def delete(self, request, *args, **kwargs):
        book = self.get_object()
        messages.success(request, f'图书《{book.title}》已删除')
        return super().delete(request, *args, **kwargs)


# ==================== 分类管理 ====================
class CategoryListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """分类列表（管理员）"""
    model = Category
    template_name = 'books/category_list.html'
    context_object_name = 'categories'

    def test_func(self):
        return self.request.user.is_staff


class CategoryCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    """新增分类"""
    model = Category
    form_class = CategoryForm
    template_name = 'books/category_form.html'
    success_url = reverse_lazy('category_list')

    def test_func(self):
        return self.request.user.is_staff

    def form_valid(self, form):
        messages.success(self.request, '分类添加成功！')
        return super().form_valid(form)


class CategoryDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """删除分类"""
    model = Category
    success_url = reverse_lazy('category_list')

    def test_func(self):
        return self.request.user.is_staff

    def delete(self, request, *args, **kwargs):
        category = self.get_object()
        messages.success(request, f'分类"{category.name}"已删除')
        return super().delete(request, *args, **kwargs)


# ==================== 借阅管理 ====================
@login_required
def borrow_book(request, pk):
    """借阅图书"""
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BorrowForm(request.POST)
        if form.is_valid():
            # 检查是否已借阅此书
            if Borrow.objects.filter(user=request.user, book=book, status='borrowing').exists():
                messages.warning(request, '您已借阅此书，请先归还后再借')
                return redirect('book_detail', pk=pk)
            # 检查可借数量
            if book.available_copies <= 0:
                messages.error(request, '抱歉，此书暂无库存')
                return redirect('book_detail', pk=pk)
            # 创建借阅记录
            borrow = form.save(commit=False)
            borrow.user = request.user
            borrow.book = book
            borrow.save()
            # 更新库存
            book.available_copies -= 1
            book.update_status()
            messages.success(request, f'成功借阅《{book.title}》，请在{borrow.due_date}前归还')
            return redirect('my_borrows')
    return redirect('book_detail', pk=pk)


@login_required
def return_book(request, pk):
    """归还图书"""
    borrow = get_object_or_404(Borrow, pk=pk, user=request.user, status='borrowing')
    if request.method == 'POST':
        borrow.return_date = date.today()
        borrow.status = 'returned'
        borrow.save()
        # 更新库存
        book = borrow.book
        book.available_copies += 1
        book.update_status()
        # 计算逾期天数
        days_overdue = (borrow.return_date - borrow.due_date).days
        if days_overdue > 0:
            messages.warning(request, f'归还成功！您已逾期{days_overdue}天归还《{book.title}》')
        else:
            messages.success(request, f'《{book.title}》归还成功，感谢您按时归还！')
        return redirect('my_borrows')
    return render(request, 'books/return_confirm.html', {'borrow': borrow})


@login_required
def my_borrows(request):
    """我的借阅记录"""
    status_filter = request.GET.get('status', '')
    borrows = Borrow.objects.filter(user=request.user).select_related('book')
    if status_filter:
        borrows = borrows.filter(status=status_filter)
    # 检查逾期状态
    for borrow in borrows:
        if borrow.is_overdue():
            borrow.status = 'overdue'
            borrow.save()
    context = {
        'borrows': borrows,
        'status_filter': status_filter,
        'borrowing_count': Borrow.objects.filter(user=request.user, status='borrowing').count(),
        'returned_count': Borrow.objects.filter(user=request.user, status='returned').count(),
    }
    return render(request, 'books/my_borrows.html', context)


@login_required
def all_borrows(request):
    """所有借阅记录（管理员）"""
    if not request.user.is_staff:
        messages.error(request, '您没有管理员权限')
        return redirect('home')
    borrows = Borrow.objects.select_related('user', 'book').all()
    status_filter = request.GET.get('status', '')
    if status_filter:
        borrows = borrows.filter(status=status_filter)
    context = {
        'borrows': borrows,
        'status_filter': status_filter,
    }
    return render(request, 'books/all_borrows.html', context)


# ==================== 个人中心 ====================
@login_required
def profile(request):
    """个人中心"""
    context = {
        'user': request.user,
        'borrowing_count': Borrow.objects.filter(user=request.user, status='borrowing').count(),
        'total_borrowed': Borrow.objects.filter(user=request.user).count(),
    }
    return render(request, 'books/profile.html', context)
