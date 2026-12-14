from django.core.management.base import BaseCommand

from billing.services import send_debt_reminders


class Command(BaseCommand):
    help = "Muddati o'tgan qarzdorlarga eslatma SMS yuboradi (haftasiga 1 martadan ko'p emas)"

    def handle(self, *args, **options):
        n = send_debt_reminders()
        self.stdout.write(self.style.SUCCESS(f"Eslatma yuborildi: {n}"))