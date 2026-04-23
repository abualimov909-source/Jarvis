import logging
from datetime import date
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

import database as db

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("start"))
async def cmd_start(message: Message):
    name = message.from_user.first_name or "do'stim"
    await message.answer(
        f"👋 Salom, {name}!\n\n"
        "🤖 *Jarvis* - shaxsiy yordamchingiz!\n\n"
        "💰 *Xarajatlar* — matn yuboring:\n"
        "  `15000 ovqat` yoki `20000 taxi`\n\n"
        "✅ *Vazifalar* — matn yuboring:\n"
        "  `bugun sport zaliga bor` yoki `ertaga kitob o'qi`\n\n"
        "🎤 *Ovozli xabarlar* — men matnga aylantiraman!\n\n"
        "🤖 *AI yordamchi* — istalgan savolga javob beraman!\n\n"
        "/yordam - barcha buyruqlar",
        parse_mode="Markdown"
    )


@router.message(Command("yordam"))
@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "📖 *Buyruqlar ro'yxati*\n\n"
        "/start — Xush kelibsiz xabari\n"
        "/yordam — Yordam oynasi\n"
        "/stats — Kunlik xarajatlar statistikasi\n"
        "/tasks — Vazifalar ro'yxati\n"
        "/add_expense — Xarajat qo'shish\n"
        "/add_task — Vazifa qo'shish\n"
        "/done [id] — Vazifani bajarilgan deb belgilash\n\n"
        "💰 *Xarajat misollari:*\n"
        "`15000 ovqat`\n"
        "`20000 taxi`\n"
        "`5000 kofe`\n\n"
        "✅ *Vazifa misollari:*\n"
        "`bugun uy tozalash`\n"
        "`ertaga uchrashuv`\n"
        "`23.04.2026 dori ich`\n\n"
        "🎤 *Ovozli xabar:* yuboring, men matnga aylantiraman!",
        parse_mode="Markdown"
    )


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    user_id = message.from_user.id
    today = date.today().isoformat()
    
    rows = await db.get_daily_expenses(user_id, today)
    stats = await db.get_expense_stats(user_id, today)
    
    if not rows:
        await message.answer(f"📊 Bugun ({today}) hech qanday xarajat yo'q.")
        return
    
    total = sum(r["amount"] for r in rows)
    
    lines = [f"📊 *{today} kunlik xarajatlar*\n"]
    lines.append("*Kategoriyalar bo'yicha:*")
    for s in stats:
        lines.append(f"  • {s['category'].capitalize()}: {s['total']:,.0f} so'm")
    
    lines.append(f"\n💸 *Jami: {total:,.0f} so'm*")
    lines.append(f"\n*Barcha xarajatlar:*")
    for r in rows:
        lines.append(f"  {r['category'].capitalize()} — {r['amount']:,.0f} so'm - {r['description']}")
    
    await message.answer("\n".join(lines), parse_mode="Markdown")


@router.message(Command("tasks"))
async def cmd_tasks(message: Message):
    user_id = message.from_user.id
    tasks = await db.get_tasks(user_id)
    
    if not tasks:
        await message.answer("✅ Hech qanday bajarilmagan vazifa yo'q!")
        return
    
    lines = ["📋 *Vazifalar ro'yxati*\n"]
    today = date.today().isoformat()
    
    for t in tasks:
        due = t["due_date"]
        if due == today:
            label = "📌 Bugun"
        elif due > today:
            label = f"📅 {due}"
        else:
            label = f"⚠️ Muddat o'tgan ({due})"
        lines.append(f"{label} — {t['title']} (ID: {t['id']})")
    
    lines.append("\n_/done [id] - vazifani bajarilgan deb belgilash_")
    await message.answer("\n".join(lines), parse_mode="Markdown")


@router.message(Command("done"))
async def cmd_done(message: Message):
    user_id = message.from_user.id
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer("⚠️ *Ishlatilishi:* `/done [id]`", parse_mode="Markdown")
        return
    task_id = int(parts[1])
    success = await db.complete_task(task_id, user_id)
    if success:
        await message.answer(f"✅ {task_id}-vazifa bajarildi!")
    else:
        await message.answer(f"❌ {task_id}-vazifa topilmadi.")


@router.message(Command("add_expense"))
async def cmd_add_expense(message: Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.answer("⚠️ *Ishlatilishi:* `/add_expense [summa] [izoh]`\n\nMasalan: `/add_expense 15000 ovqat`", parse_mode="Markdown")
        return
    
    try:
        amount = float(parts[1])
        description = parts[2] if len(parts) > 2 else "Xarajat"
        from nlp import detect_category
        category = detect_category(description)
        await db.add_expense(message.from_user.id, amount, category, description, date.today().isoformat())
        await message.answer(f"✅ {amount:,.0f} so'm '{category}' kategoriyasiga qo'shildi!")
    except ValueError:
        await message.answer("❌ Summa noto'g'ri formatda.")


@router.message(Command("add_task"))
async def cmd_add_task(message: Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.answer("⚠️ *Ishlatilishi:* `/add_task [nomi] [sana]`\n\nMasalan: `/add_task Uchrashuv 2026-04-30`", parse_mode="Markdown")
        return
    
    title = parts[1]
    due_date = date.today().isoformat()
    
    if len(parts) > 2:
        due_date = parts[2]
    
    await db.add_task(message.from_user.id, title, due_date)
    await message.answer(f"✅ Vazifa qo'shildi:\n📝 {title}\n📅 Muddat: {due_date}")