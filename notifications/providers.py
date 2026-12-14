import logging
from django.conf import settings

logger = logging.getLogger(__name__)


class SMSError(Exception):


    """Provayder SMS'ni qabul qilmadi."""


class BaseProvider:
    def send(self, phone: str, text: str) -> str:
        """Muvaffaqiyatli bo'lsa provayderdagi xabar ID'sini qaytaradi, aks holda SMSError."""
        raise NotImplementedError


class ConsoleProvider(BaseProvider):
    """Dev uchun: SMS yubormaydi, terminalga chiqaradi."""
    def send(self, phone, text):
        print(f"[SMS -> {phone}] {text}")
        return "console"


def get_provider() -> BaseProvider:
     # Eskiz 7-bo'limda qo'shiladi
     return ConsoleProvider()
