import logging
from aiogram import Router, F
from aiogram.types import Message

import database as db
from nlp import classify_intent, parse_expense, parse_task, Intent
from openai_service import chat, gpt_parse_expense

router = Router()
logger = logging.getLogger(__name__)

# Suhbat tarixi
_history: dict[int, list[dict]] = {}

def _category_emoji(cat: str) -> str:
    emojis = {
        "food": "🍔", "transport": "🚗", "shopping": "🛍", "health": "💊",
        "education": "📚", "entertainment": "🎬", "utilities": "💡",
        "transfer": "💸", "personal": "💈", "other": "📦"
    }
    return emojis.get(cat, "💰")

async def process_text(message: Message, text: str):
    user_id = message.from_user.id
    intent = classify_intent(text)
    logger.info(f"User {user_id}: intent={intent}, text={text[:50]}")

    # XARAJAT
    if intent == Intent.EXPENSE:
        data = parse_expense(text)
        if data is None:
            data = await gpt_parse_expense(text)
        
        if data:
            await db.add_expense(
                user_id=user_id,
                amount=data["amount"],
                category=data["category"],
                description=data["description"],
                expense_date=data["date"],
            )
            emoji = _category_emoji(data["category"])
            await message.answer(
                f"{emoji} *Xarajat saqlandi!*\n"
                f"  Miqdori: {data['amount']:,.0f} so'm\n"
                f"  Kategoriya: {data['category'].capitalize()}\n\n"
                f"_/stats - kunlik hisobot_",
                parse_mode="Markdown"
            )
            return
        intent = Intent.GENERAL

    # VAZIFA
    if intent == Intent.TASK:
        data = parse_task(text)
        if data:
            await db.add_task(
                user_id=user_id,
                title=data["title"],
                due_date=data["due_date"],
            )
            await message.answer(
                f"✅ *Vazifa qo'shildi!*\n"
                f"  {data['title']}\n"
                f"  Muddat: {data['due_date']}\n\n"
                f"_/tasks - vazifalar ro'yxati_",
                parse_mode="Markdown"
            )
            return
        intent = Intent.GENERAL

    # AI CHAT
    await message.chat.do("typing")
    reply = await chat(text, _history.get(user_id))
    await message.answer(reply)


@router.message(F.text)
async def handle_text(message: Message):
    text = message.text.strip()
    if text and not text.startswith('/'):
        await process_text(message, text)