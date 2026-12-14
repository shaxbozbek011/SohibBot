from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone
from config import settings

phone_validator = RegexValidator(r"^998\d{9}$", "Telefon 998901234567 ko'rinishida bo'lsin")


class Student(models.Model):
    full_name = models.CharField("O'quvchi F.I.Sh.", max_length=150)
    parent_name = models.CharField("Ota-ona ismi", max_length=150)
    parent_phone = models.CharField("Ota-ona telefoni", max_length=12, validators=[phone_validator])
    monthly_fee = models.PositiveIntegerField("Oylik to'lov (so'm)", default=settings.DEFAULT_MONTHLY_FEE)
    group_name = models.CharField("Guruh", max_length=50, blank=True)
    joined_at = models.DateField("Qo'shilgan sana", default=timezone.localdate)
    is_active = models.BooleanField("Faol", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name






