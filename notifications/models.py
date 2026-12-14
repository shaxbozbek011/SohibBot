from django.db import models


class SMSLog(models.Model):
    class Kind(models.TextChoices):
        PAYMENT = "payment", "To'lov qabul qilindi"
        REMINDER = "reminder", "Kechikish eslatmasi"

    class Status(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        SENT = "sent", "Yuborildi"
        FAILED = "failed", "Xato"


    student = models.ForeignKey("students.Student", null=True, on_delete=models.SET_NULL,related_name="sms_logs")
    phone = models.CharField(max_length=12)
    text = models.TextField()
    kind = models.CharField(max_length=20, choices=Kind.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    provider_id = models.CharField(max_length=100, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
       ordering = ["-created_at"]
