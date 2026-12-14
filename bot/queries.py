import functools
from asgiref.sync import sync_to_async
from django.db import close_old_connections
from billing import services as billing
from students.models import Student


def db_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        close_old_connections()
        try:
            return func(*args, **kwargs)
        finally:
            close_old_connections()

    return sync_to_async(wrapper)


@db_call
def active_students():
    return list(Student.objects.filter(is_active=True))


@db_call
def get_student(student_id: int):
    return Student.objects.get(pk=student_id)


@db_call
def create_student(full_name, parent_name, parent_phone, monthly_fee):
    student = Student.objects.create(full_name=full_name, parent_name=parent_name,
                                     parent_phone=parent_phone, monthly_fee=monthly_fee)
    billing.generate_monthly_charges()  # joriy oy uchun hisob darrov yaratiladi (idempotent)
    return student


@db_call
def pay(student_id: int, amount: int) -> dict:
    student = Student.objects.get(pk=student_id)
    billing.register_payment(student, amount)
    log = student.sms_logs.first()
    return {"name": student.full_name, "balance": billing.get_balance(student),
            "sms": log.get_status_display() if log else "-"}


@db_call
def student_card(student_id: int) -> dict:
    s = Student.objects.get(pk=student_id)
    return {"student": s, "balance": billing.get_balance(s),
            "ledger": billing.student_ledger(s)[-8:]}


@db_call
def debtors() -> list:
    return [(s.full_name, -s.balance, billing.unpaid_since(s)) for s in billing.get_debtors()]


@db_call
def report(year: int, month: int) -> dict:
    return billing.monthly_report(year, month)
