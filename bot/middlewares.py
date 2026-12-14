from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message
from django.conf import settings


class TrainerOnlyMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = data.get("event_from_user")
        if user is None or user.id not in settings.TRAINER_IDS:
            uid = user.id if user else "?"
            if isinstance(event, Message):
                # ID'ni ko'rsatamiz: trener shuni sizga yuboradi, siz .env ga qo'shasiz
                await event.answer(f"Bu bot faqat trener uchun.\nSizning Telegram ID: {uid}")
            elif isinstance(event, CallbackQuery):
                await event.answer("Ruxsat yo'q", show_alert=True)
            return None
        return await handler(event, data)

