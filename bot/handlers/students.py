from html import escape
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message
from django.conf import settings
from bot import queries as q
from bot.keyboards import BTN_ADD, BTN_STUDENTS, MENU_TEXTS, main_menu, students_kb
from notifications.services import fmt_money
from students.utils import normalize_phone
from aiogram.types import CallbackQuery
from notifications.services import balance_text

router = Router()


class AddStudent(StatesGroup):
    full_name = State()
    parent_name = State()
    parent_phone = State()
    fee = State()


@router.message(F.text == BTN_ADD)
async def add_start(message: Message, state: FSMContext):
    await state.clear()
    await state.set_state(AddStudent.full_name)
    await message.answer("O'quvchining ism-familiyasi:\n(bekor qilish: /cancel)")


@router.message(AddStudent.full_name, F.text, ~F.text.in_(MENU_TEXTS))
async def add_full_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text.strip())
    await state.set_state(AddStudent.parent_name)
    await message.answer("Ota-onasining ismi:")


@router.message(AddStudent.parent_name, F.text, ~F.text.in_(MENU_TEXTS))
async def add_parent_name(message: Message, state: FSMContext):
    await state.update_data(parent_name=message.text.strip())
    await state.set_state(AddStudent.parent_phone)
    await message.answer("Ota-onasining telefon raqami (masalan: 90 123 45 67):")


@router.message(AddStudent.parent_phone, F.text, ~F.text.in_(MENU_TEXTS))
async def add_parent_phone(message: Message, state: FSMContext):
    phone = normalize_phone(message.text)
    if phone is None:
        await message.answer("Raqam noto'g'ri. Qayta yozing, masalan: 90 123 45 67")
        return
    await state.update_data(parent_phone=phone)
    await state.set_state(AddStudent.fee)
    await message.answer(f"Oylik to'lov (so'm). Standart {fmt_money(settings.DEFAULT_MONTHLY_FEE)} "
                         f"uchun - (chiziqcha) yuboring:")


@router.message(AddStudent.fee, F.text, ~F.text.in_(MENU_TEXTS))
async def add_fee(message: Message, state: FSMContext):
    raw = message.text.replace(" ", "")
    if raw == "-":
        fee = settings.DEFAULT_MONTHLY_FEE
    elif raw.isdecimal() and 0 < int(raw) <= 10_000_000:
        fee = int(raw)
    else:
        await message.answer("Son kiriting (masalan 200000) yoki - yuboring.")
        return
    data = await state.get_data()
    student = await q.create_student(data["full_name"], data["parent_name"],
                                     data["parent_phone"], fee)
    await state.clear()
    await message.answer(
        f"Qo'shildi: <b>{escape(student.full_name)}</b>\n"
        f"Ota-ona: {escape(student.parent_name)}, {student.parent_phone}\n"
        f"Oylik: {fmt_money(student.monthly_fee)} so'm", reply_markup=main_menu())



@router.message(F.text == BTN_STUDENTS)
async def list_students(message: Message, state: FSMContext):
    await state.clear()
    students = await q.active_students()
    if not students:
        await message.answer("Hozircha o'quvchi yo'q.")
        return
    await message.answer("Kimning hisobini ko'ramiz?", reply_markup=students_kb(students, "hist"))
@router.callback_query(F.data.startswith("hist:"))
async def student_history(call: CallbackQuery):
    card = await q.student_card(int(call.data.split(":")[1]))
    s = card["student"]
    lines = []
    for row in card["ledger"]:
        if row["type"] == "charge":
            lines.append(f"{row['date']:%m.%Y}  hisoblandi  -{fmt_money(abs(row['amount']))}")
        else:
            lines.append(f"{row['date']:%d.%m.%Y}  to'ladi  +{fmt_money(row['amount'])}")
    history = "\n".join(lines) if lines else "Hali yozuv yo'q"
    await call.message.answer(
        f"<b>{escape(s.full_name)}</b>\n"
        f"Ota-ona: {escape(s.parent_name)}, {s.parent_phone}\n"
        f"Oylik: {fmt_money(s.monthly_fee)} so'm\n"
        f"Holat: <b>{balance_text(card['balance'])}</b>\n\n"
        f"<b>So'nggi yozuvlar</b>\n{history}")
    await call.answer()
