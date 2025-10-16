from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "assigned_to", "status", "created_by", "deadline", "created_at")
    search_fields = ("title", "description")
    list_filter = ("status", "created_by")
