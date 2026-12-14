from html import escape
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from django.utils import timezone
from bot import queries as q
from bot.keyboards import BTN_DEBTORS, BTN_REPORT
from notifications.services import fmt_money

router = Router()

@router.message(F.text == BTN_DEBTORS)
async def show_debtors(message: Message, state: FSMContext):
    await state.clear()
    rows = await q.debtors()
    if not rows:
        await message.answer("Qarzdor yo'q. Barakalla!")
        return
    lines = [f"{i}. {escape(name)}: {fmt_money(debt)} so'm ({since:%m.%Y} dan)"
             for i, (name, debt, since) in enumerate(rows, 1)]
    total = sum(debt for _, debt, _ in rows)
    await message.answer("<b>Qarzdorlar</b>\n" + "\n".join(lines) +
                         f"\n\n<b>Jami qarz: {fmt_money(total)} so'm</b>")


@router.message(F.text == BTN_REPORT)
async def show_report(message: Message, state: FSMContext):
    await state.clear()
    today = timezone.localdate()
    prev = (today.year - 1, 12) if today.month == 1 else (today.year, today.month - 1)
    for year, month in (prev, (today.year, today.month)):
        r = await q.report(year, month)
        payers = "\n".join(f"- {escape(x['student__full_name'])}: {fmt_money(x['total'])}"
                           for x in r["payers"]) or "- hali to'lov yo'q"
        await message.answer(
            f"<b>Hisobot: {month:02d}.{year}</b>\n"
            f"Hisoblangan: {fmt_money(r['charged'])} so'm\n"
            f"Tushgan: <b>{fmt_money(r['received'])} so'm</b>\n\n"
            f"To'laganlar:\n{payers}")



