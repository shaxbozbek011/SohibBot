import asyncio
from django.core.management.base import BaseCommand
from bot.main import main
class Command(BaseCommand):
    help = "Sohibjunior Telegram botini ishga tushiradi"
    def handle(self, *args, **options):
        self.stdout.write("Bot ishga tushdi. To'xtatish: Ctrl+C")
        asyncio.run(main())