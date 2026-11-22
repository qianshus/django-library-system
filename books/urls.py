from django.urls import path
from . import views

urlpatterns = [
    # 认证
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # 首页
    path('', views.home, name='home'),

    # 图书
    path('books/', views.BookListView.as_view(), name='book_list'),
    path('books/<int:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    path('books/add/', views.BookCreateView.as_view(), name='book_add'),
    path('books/<int:pk>/edit/', views.BookUpdateView.as_view(), name='book_edit'),
    path('books/<int:pk>/delete/', views.BookDeleteView.as_view(), name='book_delete'),

    # 分类
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/add/', views.CategoryCreateView.as_view(), name='category_add'),
    path('categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category_delete'),

    # 借阅
    path('books/<int:pk>/borrow/', views.borrow_book, name='borrow_book'),
    path('borrows/<int:pk>/return/', views.return_book, name='return_book'),
    path('my-borrows/', views.my_borrows, name='my_borrows'),
    path('all-borrows/', views.all_borrows, name='all_borrows'),

    # 个人中心
    path('profile/', views.profile, name='profile'),
]
