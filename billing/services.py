from datetime import date
from django.conf import settings
from django.db import transaction
from django.db.models import F, IntegerField, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone
from notifications import services as sms
from students.models import Student
from .models import Charge, Payment
import calendar

def _total(qs) -> int:
    return qs.aggregate(total=Coalesce(Sum("amount"), 0))["total"]


# ---------- Balans ----------
def get_balance(student: Student) -> int:
    """Musbat = oldindan to'langan, manfiy = qarz, 0 = hisob teng."""
    return _total(student.payments.all()) - _total(student.charges.all())

def _sum_subquery(model):
    return Coalesce(
        Subquery(
            model.objects.filter(student=OuterRef("pk"))
            .order_by().values("student")
            .annotate(total=Sum("amount")).values("total"),
            output_field=IntegerField(),
        ),
        Value(0),
    )


def students_with_balance(qs=None):
    """Hamma o'quvchini balansi bilan bitta so'rovda olib keladi (N+1 muammosiz)."""
    qs = Student.objects.all() if qs is None else qs
    return (qs.annotate(paid=_sum_subquery(Payment), charged=_sum_subquery(Charge)).annotate(balance=F("paid") - F("charged")))



def get_debtors():
    base = Student.objects.filter(is_active=True)
    return students_with_balance(base).filter(balance__lt=0).order_by("balance")



def due_date_for(month: date) -> date:
    return month.replace(day=settings.PAYMENT_DUE_DAY)


def unpaid_since(student: Student):
    """Qarz boshlangan birinchi oy (FIFO: to'lov eng eski oylarni birinchi yopadi)."""
    remaining = _total(student.payments.all())
    for charge in student.charges.order_by("month"):
        if remaining >= charge.amount:
            remaining -= charge.amount
        else:
            return charge.month
    return None



# ---------- To'lov ----------
def register_payment(student, amount, paid_at=None, note="", notify=True) -> Payment:
    if amount <= 0:
        raise ValueError("Summa musbat bo'lishi kerak")
    with transaction.atomic():
        payment = Payment.objects.create(
           student=student, amount=amount, paid_at=paid_at or timezone.localdate(), note=note)
    if notify:  # tranzaksiyadan KEYIN: SMS xato bersa ham to'lov saqlanib qoladi
        sms.send_payment_sms(student, payment, get_balance(student))
    return payment



# ---------- Oylik hisoblash (idempotent) ----------
def round_to_thousand(amount: int) -> int:
    """500 va undan yuqorisi 1000 ga, 500 dan kami 0 ga yaxlitlanadi."""
    return (amount + 500) // 1000 * 1000


def first_month_fee(student, month: date) -> int:
    """Kelgan oyda kelgan kundan oy oxirigacha, boshqa oylarda to'liq summa."""
    joined = student.joined_at
    if (joined.year, joined.month) != (month.year, month.month) or joined.day == 1:
        return student.monthly_fee
    days_in_month = calendar.monthrange(month.year, month.month)[1]
    days_left = days_in_month - joined.day + 1
    return round_to_thousand(student.monthly_fee * days_left // days_in_month)


def generate_monthly_charges(month: date = None) -> int:
    month = (month or timezone.localdate()).replace(day=1)
    created = 0
    for student in Student.objects.filter(is_active=True):
        if student.joined_at.replace(day=1) > month:
            continue                       # bu oyda hali kelmagan
        _, was_created = Charge.objects.get_or_create(
            student=student, month=month,
            defaults={"amount": first_month_fee(student, month)})
        created += int(was_created)
    return created


# ---------- Eslatmalar ----------
def send_debt_reminders(today: date = None) -> int:
    today = today or timezone.localdate()
    sent = 0
    for student in get_debtors():
        since = unpaid_since(student)
        if since is None:
            continue
        due = due_date_for(since)
        if today <= due:
            continue          # muddat hali o'tmagan
        if sms.reminded_recently(student, settings.REMINDER_EVERY_DAYS):
            continue          # yaqinda eslatilgan, bezovta qilmaymiz
        sms.send_reminder_sms(student, debt=-student.balance, due=due)
        sent += 1
    return sent



# ---------- Hisobot va tarix ----------
def month_bounds(year: int, month: int):
    start = date(year, month, 1)
    end = date(year + (month == 12), month % 12 + 1, 1)
    return start, end


def monthly_report(year: int, month: int) -> dict:
    start, end = month_bounds(year, month)
    payments = Payment.objects.filter(paid_at__gte=start, paid_at__lt=end)
    payers = (payments.values("student__full_name").annotate(total=Sum("amount"))
              .order_by("student__full_name"))
    return {
        "month": start,
        "received": _total(payments),  # shu oy ichida tushgan pul
        "charged": _total(Charge.objects.filter(month=start)),  # shu oyga hisoblangan
        "payers": list(payers),
    }


def student_ledger(student: Student) -> list:
    rows = [{"date": c.month, "type": "charge", "amount": -c.amount} for c in student.charges.all()]
    rows += [{"date": p.paid_at, "type": "payment", "amount": p.amount} for p in student.payments.all()]
    return sorted(rows, key=lambda r: r["date"])




