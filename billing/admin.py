from django.contrib import admin
from .models import Charge, Payment


@admin.register(Charge)
class ChargeAdmin(admin.ModelAdmin):
   list_display = ("student", "month", "amount")
   list_filter = ("month",)
   search_fields = ("student__full_name",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
   list_display = ("student", "amount", "paid_at", "note")
   list_filter = ("paid_at",)
   search_fields = ("student__full_name",)


   