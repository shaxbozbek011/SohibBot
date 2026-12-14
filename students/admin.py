from django.contrib import admin
from .models import Student



@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "parent_name", "parent_phone", "monthly_fee", "group_name", "is_active")
    list_filter = ("is_active", "group_name")
    search_fields = ("full_name", "parent_name", "parent_phone")