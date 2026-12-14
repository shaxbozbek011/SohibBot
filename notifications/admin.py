from django.contrib import admin
from .models import SMSLog


@admin.register(SMSLog)
class SMSLogAdmin(admin.ModelAdmin):
   list_display = ("created_at", "student", "phone", "kind", "status")
   list_filter = ("kind", "status")
   readonly_fields = [f.name for f in SMSLog._meta.fields]