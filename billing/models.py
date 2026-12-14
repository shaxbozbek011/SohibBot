from django.db import models
from django.utils import timezone
from students.models import Student

class Charge(models.Model):
    """Oylik hisoblangan summa. `month` har doim oyning 1-sanasi."""
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="charges")
    month = models.DateField()
    amount = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-month"]
        constraints = [
            models.UniqueConstraint(fields=["student", "month"], name="uniq_charge_student_month"),
    ]

    def __str__(self):
        return f"{self.student} {self.month:%m.%Y} {self.amount}"


class Payment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.PROTECT, related_name="payments")
    amount = models.PositiveIntegerField()
    paid_at = models.DateField(default=timezone.localdate)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    class Meta:
      ordering = ["-paid_at", "-id"]


    def __str__(self):
      return f"{self.student} +{self.amount} ({self.paid_at})"
