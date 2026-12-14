from html import escape
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot import queries as q
from bot.keyboards import BTN_PAY, MENU_TEXTS, students_kb
from notifications.services import balance_text, fmt_money

router = Router()
MAX_PAYMENT = 50_000_000   # xato nol qo'shib yuborishdan himoya

class PaymentForm(StatesGroup):
    amount = State()
    confirm = State()


@router.message(F.text == BTN_PAY)
async def pay_start(message: Message, state: FSMContext):
    await state.clear()
    students = await q.active_students()
    if not students:
        await message.answer("Hozircha o'quvchi yo'q. Avval o'quvchi qo'shing.")
        return
    await message.answer("Kim to'lov qildi?", reply_markup=students_kb(students, "pay"))


@router.callback_query(F.data.startswith("pay:"))
async def pay_student(call: CallbackQuery, state: FSMContext):
    await state.set_state(PaymentForm.amount)
    await state.update_data(student_id=int(call.data.split(":")[1]))
    await call.message.answer("Summani kiriting (so'mda). Masalan: 200000")
    await call.answer()


@router.message(PaymentForm.amount, F.text, ~F.text.in_(MENU_TEXTS))
async def pay_amount(message: Message, state: FSMContext):
    raw = message.text.replace(" ", "")
    if not raw.isdecimal() or int(raw) <= 0:
        await message.answer("Faqat musbat son kiriting. Masalan: 200000")
        return
    amount = int(raw)
    if amount > MAX_PAYMENT:
        await message.answer("Summa juda katta ko'rinadi, tekshirib qayta kiriting.")
        return
    data = await state.get_data()
    student = await q.get_student(data["student_id"])
    await state.update_data(amount=amount)
    await state.set_state(PaymentForm.confirm)
    kb = InlineKeyboardBuilder()
    kb.button(text="Ha, saqlash", callback_data="pay_ok")
    kb.button(text="Bekor qilish", callback_data="pay_no")
    await message.answer(f"<b>{escape(student.full_name)}</b>: {fmt_money(amount)} so'm. Saqlaymizmi?",
                         reply_markup=kb.as_markup())


@router.callback_query(PaymentForm.confirm, F.data == "pay_ok")
async def pay_confirm(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.clear()                       # avval tozalaymiz: qayta bosilsa ikkinchi marta yozilmaydi
    res = await q.pay(data["student_id"], data["amount"])
    await call.message.edit_text(
        f"Saqlandi: <b>{escape(res['name'])}</b>\n"
        f"To'lov: {fmt_money(data['amount'])} so'm\n"
        f"Qoldiq: {balance_text(res['balance'])}\n"
        f"Ota-onaga SMS: {res['sms']}")
    await call.answer()


@router.callback_query(PaymentForm.confirm, F.data == "pay_no")
async def pay_cancel(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await call.message.edit_text("Bekor qilindi.")
    await call.answer()


