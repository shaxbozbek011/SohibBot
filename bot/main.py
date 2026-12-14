from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from django.conf import settings

from .handlers import payments, reports, start, students
from .middlewares import TrainerOnlyMiddleware


async def main():
    if not settings.BOT_TOKEN:
        raise SystemExit("BOT_TOKEN .env faylida yo'q")

    bot = Bot(token=settings.BOT_TOKEN,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.outer_middleware(TrainerOnlyMiddleware())
    dp.callback_query.outer_middleware(TrainerOnlyMiddleware())

    # tartib muhim: start.router birinchi, shunda /cancel har qanday holatda ishlaydi
    dp.include_routers(start.router, students.router, payments.router, reports.router)
    await dp.start_polling(bot)


