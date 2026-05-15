# slide pág. 13 — tasks/admin.py
from django.contrib import admin
from .models import Category, Task


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ("id", "name")
    search_fields = ("name",)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display  = ("title", "priority", "is_done", "category", "created_at")
    list_filter   = ("priority", "is_done", "category")
    search_fields = ("title",)
