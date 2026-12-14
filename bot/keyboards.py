from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


BTN_PAY = "To'lov kiritish"
BTN_ADD = "Yangi o'quvchi"
BTN_DEBTORS = "Qarzdorlar"
BTN_REPORT = "Oylik hisobot"
BTN_STUDENTS = "O'quvchilar"
MENU_TEXTS = {BTN_PAY, BTN_ADD, BTN_DEBTORS, BTN_REPORT, BTN_STUDENTS}


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_PAY), KeyboardButton(text=BTN_ADD)],
            [KeyboardButton(text=BTN_DEBTORS), KeyboardButton(text=BTN_REPORT)],
            [KeyboardButton(text=BTN_STUDENTS)],
        ],
        resize_keyboard=True,
    )


def students_kb(students, prefix: str):
    """O'quvchilar ro'yxati: bosilganda callback_data = '<prefix>:<id>' keladi."""
    b = InlineKeyboardBuilder()
    for s in students:
        b.button(text=s.full_name, callback_data=f"{prefix}:{s.id}")
    b.adjust(2)
    return b.as_markup()