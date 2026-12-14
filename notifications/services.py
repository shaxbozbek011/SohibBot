import logging
from datetime import timedelta
from django.conf import settings
from django.utils import timezone
from .models import SMSLog
from .providers import get_provider

logger = logging.getLogger(__name__)


def fmt_money(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def balance_text(balance: int) -> str:
    if balance < 0:
        return f"qarz {fmt_money(-balance)} so'm"
    if balance > 0:
        return f"oldindan {fmt_money(balance)} so'm"
    return "qarz yo'q"


def payment_text(student, payment, balance: int) -> str:
    return (f"Hurmatli {student.parent_name}, {student.full_name} uchun "
            f"{fmt_money(payment.amount)} so'm to'lov qabul qilindi. "
            f"Qoldiq: {balance_text(balance)}. {settings.CLUB_NAME}")


def reminder_text(student, debt: int, due) -> str:
    return (f"Hurmatli {student.parent_name}, {student.full_name} uchun "
            f"{due:%d.%m.%Y} gacha to'lov qilinmadi. Qarz: {fmt_money(debt)} so'm. "
            f"Iltimos, to'lovni amalga oshiring. {settings.CLUB_NAME}")


def _send(student, kind, text) -> SMSLog:
    log = SMSLog.objects.create(student=student, phone=student.parent_phone, text=text, kind=kind)
    try:
        log.provider_id = get_provider().send(student.parent_phone, text)
        log.status = SMSLog.Status.SENT  # provayder QABUL QILDI (yetib borishi alohida)
    except Exception as exc:  # SMS xatosi asosiy jarayonni to'xtatmasin
        logger.exception("SMS yuborilmadi: %s", student)
        log.status = SMSLog.Status.FAILED
        log.error = str(exc)[:500]
    log.save()
    return log


def send_payment_sms(student, payment, balance: int) -> SMSLog:
    return _send(student, SMSLog.Kind.PAYMENT, payment_text(student, payment, balance))


def send_reminder_sms(student, debt: int, due) -> SMSLog:
    return _send(student, SMSLog.Kind.REMINDER, reminder_text(student, debt, due))


def reminded_recently(student, days: int) -> bool:
    since = timezone.now() - timedelta(days=days)
    return SMSLog.objects.filter(student=student, kind=SMSLog.Kind.REMINDER,
                                 status=SMSLog.Status.SENT, created_at__gte=since).exists()

