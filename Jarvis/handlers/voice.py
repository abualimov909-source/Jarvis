import logging
from aiogram import Router, F, Bot
from aiogram.types import Message

from openai_service import transcribe_voice

router = Router()
logger = logging.getLogger(__name__)


@router.message(F.voice)
async def handle_voice(message: Message, bot: Bot):
    await message.answer("🎤 Ovozli xabar qabul qilindi. Matnga aylantirilmoqda...")

    try:
        voice = message.voice
        file = await bot.get_file(voice.file_id)
        file_bytes = await bot.download_file(file.file_path)
        
        text = await transcribe_voice(file_bytes.read())
        
        if not text:
            await message.answer(
                "❌ Ovozli xabarni matnga aylantirib bo'lmadi.\n\n"
                "📝 Iltimos, matnli xabar yuboring yoki /yordam bosing."
            )
            return
        
        await message.answer(f"📝 *Matn:* {text}", parse_mode="Markdown")
        
        # Matnli xabar sifatida qayta ishlash
        from handlers.messages import process_text
        await process_text(message, text)
        
    except Exception as e:
        logger.error(f"Voice error: {e}")
        await message.answer("⚠️ Xatolik yuz berdi. Qaytadan urunib ko'ring.")