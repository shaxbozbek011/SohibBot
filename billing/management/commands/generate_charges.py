from django.core.management.base import BaseCommand

from billing.services import generate_monthly_charges


class Command(BaseCommand):
    help = "Faol o'quvchilarga joriy oy uchun to'lov hisoblaydi (qayta ishlatsa xavfsiz)"

    def handle(self, *args, **options):
        n = generate_monthly_charges()
        self.stdout.write(self.style.SUCCESS(f"Yangi hisoblangan: {n}"))