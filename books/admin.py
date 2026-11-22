from django.contrib import admin
from .models import Category, Book, Borrow


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description', 'created_at']
    list_per_page = 20
    search_fields = ['name']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'author', 'isbn', 'category', 'total_copies', 'available_copies', 'status']
    list_filter = ['status', 'category']
    search_fields = ['title', 'author', 'isbn']
    list_per_page = 20


@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'book', 'borrow_date', 'due_date', 'return_date', 'status']
    list_filter = ['status']
    search_fields = ['user__username', 'book__title']
    list_per_page = 20
