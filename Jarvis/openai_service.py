"""
AI Service - Local suhbatdosh AI (No API key needed)
"""

import logging
import random

logger = logging.getLogger(__name__)

# O'zbek tilidagi suhbat uchun javoblar
RESPONSES = {
    "salom": [
        "👋 Salom! Men Jarvis. Qanday yordam bera olaman?",
        "Assalomu alaykum! Bugun qanday kun?",
        "Salom! Siz bilan suhbatlashganimdan xursandman."
    ],
    "qalaysan": [
        "Rahmat, yaxshi! Sizning ishlaringiz qanday?",
        "Ajoyib! Siz-chi, qandaysiz?",
        "Yaxshi, rahmat so'raganiz uchun!"
    ],
    "ishlar": [
        "Ishlar zo'r! Sizga qanday yordam bera olaman?",
        "Hammasi tartibda. Sizning ishlaringiz qanday kechyapti?"
    ],
    "rahmat": [
        "Marhamat! Yana kerak bo'lsa, shu yerdaman.",
        "Arzimaydi! Doim yordamga tayyorman.",
        "Hurmat bilan!"
    ],
    "yordam": [
        "📋 *Buyruqlar:*\n/stats - Xarajatlar\n/tasks - Vazifalar\n/start - Botni qayta boshlash\n\n💬 Istalgan savolingizga javob beraman!\n🎤 Ovozli xabar ham yuborishingiz mumkin."
    ]
}

# Turli mavzular uchun javoblar
TOPIC_RESPONSES = {
    "ob-havo": "Ob-havo haqida aniq ma'lumot berolmayman, lekin sizga xarajat va vazifalarni boshqarishda yordam beraman! ☀️",
    "vaqt": f"⏰ Hozirgi vaqtni bilmayman, lekin vazifalaringizni vaqtida bajarishga yordam beraman!",
    "sport": "🏃 Sport qilish sog'liq uchun juda foydali! Vazifalaringizga sport qilishni qo'shishingiz mumkin.",
    "kitob": "📚 Kitob o'qish ajoyib! Yangi vazifa sifatida kitob o'qishni qo'shing.",
    "film": "🎬 Kino ko'rish vaqti kelganmi? Vazifalaringizga qo'shishni unutmang!",
    "uzbek": "🇺🇿 O'zbekiston go'zal diyor! Sizga qanday yordam kerak?",
    "programming": "💻 Dasturlash haqida gap ketganmi? Vazifalaringizga o'rganishni qo'shing!",
    "pul": "💰 Pul boshqaruvi muhim. Xarajatlaringizni /stats orqali kuzatib boring!",
    "vazifa": "✅ Vazifa qo'shish: /add_task [nomi] [sana]\nMasalan: /add_task Loyihani tugat 2026-04-30",
    "xarajat": "💰 Xarajat qo'shish: /add_expense [summa] [izoh]\nMasalan: /add_expense 15000 ovqat"
}

async def chat(user_message: str, history=None) -> str:
    """Local suhbatdosh AI - istalgan savolga javob beradi"""
    
    msg = user_message.lower().strip()
    
    # 1. Salomlashish
    for word in ["salom", "assalom", "hello", "hi"]:
        if word in msg:
            return random.choice(RESPONSES["salom"])
    
    # 2. Qalaysan so'rovi
    if any(word in msg for word in ["qalaysan", "qandaysan", "yaxshimisiz", "qanday"]):
        return random.choice(RESPONSES["qalaysan"])
    
    # 3. Ishlar haqida
    if "ishlar" in msg:
        return random.choice(RESPONSES["ishlar"])
    
    # 4. Rahmat
    if "rahmat" in msg or "tashakkur" in msg:
        return random.choice(RESPONSES["rahmat"])
    
    # 5. Yordam
    if "yordam" in msg or "help" in msg:
        return RESPONSES["yordam"][0]
    
    # 6. Turli mavzular
    for topic, response in TOPIC_RESPONSES.items():
        if topic in msg:
            return response
    
    # 7. Xarajat haqida gap ketsa
    expense_keywords = ["sarfladim", "pul", "sum", "to'ladim", "sotib", "xarajat", "narx"]
    if any(w in msg for w in expense_keywords):
        if re.search(r'\d+', msg):
            return await handle_expense_from_chat(msg, user_message)
        return "💰 Xarajat qo'shish uchun: /add_expense [summa] [izoh]\n\nMasalan: /add_expense 15000 ovqat"
    
    # 8. Vazifa haqida gap ketsa
    task_keywords = ["vazifa", "qilishim", "kerak", "bajarishim", "bitirishim"]
    if any(w in msg for w in task_keywords):
        return "✅ Vazifa qo'shish: /add_task [nomi] [sana]\n\nMasalan: /add_task Uchrashuv 2026-04-30\n\nVazifalaringizni /tasks orqali ko'rishingiz mumkin."
    
    # 9. Statistika haqida
    if any(w in msg for w in ["statistika", "qancha", "jami", "hisobot"]):
        return "📊 Statistika uchun /stats buyrug'ini bosing. U yerda kunlik xarajatlaringizni ko'rishingiz mumkin."
    
    # 10. Vazifalar haqida
    if "vazifalar" in msg:
        return "✅ Vazifalar ro'yxati uchun /tasks buyrug'ini bosing."
    
    # 11. Qiziqarli suhbat javoblari
    funny_responses = [
        f"🤔 Hmm, qiziq savol. Men Jarvis, xarajat va vazifalarni boshqarishda yordam beraman!",
        f"😊 '{user_message}' - bu haqida ko'p bilmayman, lekin xarajat yoki vazifa qo'shishga yordam bera olaman!",
        f"📝 Sizning xabaringiz: '{user_message}'\n\nMen shaxsiy yordamchingizman! /yordam orqali buyruqlarni ko'ring.",
        f"🤖 Jarvis: Men sizning ishlaringizni yengillashtirish uchun keldim! Xarajat va vazifalarni boshqaring.",
        f"💡 Ajoyib fikr! Buni vazifalaringizga qo'shishni xohlaysizmi? /add_task orqali qo'shing."
    ]
    return random.choice(funny_responses)


async def handle_expense_from_chat(msg: str, original: str) -> str:
    """Suhbat ichida xarajat aniqlansa"""
    import re
    numbers = re.findall(r'\d+', msg)
    if numbers:
        amount = int(numbers[0])
        if 'ming' in msg:
            amount *= 1000
        return f"💰 {amount:,.0f} so'm xarajatni aniqladim. Qo'shish uchun: /add_expense {amount} [izoh]"
    return "💰 Xarajat qo'shish uchun /add_expense [summa] [izoh] buyrug'idan foydalaning."


async def transcribe_voice(ogg_bytes: bytes) -> str:
    """Ovozli xabarni matnga aylantirish"""
    try:
        import speech_recognition as sr
        import tempfile
        import os
        from pydub import AudioSegment
        
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as tmp_ogg:
            tmp_ogg.write(ogg_bytes)
            tmp_ogg_path = tmp_ogg.name
        
        tmp_wav_path = tmp_ogg_path.replace('.ogg', '.wav')
        audio = AudioSegment.from_ogg(tmp_ogg_path)
        audio.export(tmp_wav_path, format="wav")
        
        recognizer = sr.Recognizer()
        with sr.AudioFile(tmp_wav_path) as source:
            audio_data = recognizer.record(source)
        
        try:
            text = recognizer.recognize_google(audio_data, language="uz-UZ")
        except:
            try:
                text = recognizer.recognize_google(audio_data, language="ru-RU")
            except:
                try:
                    text = recognizer.recognize_google(audio_data, language="en-US")
                except:
                    text = ""
        
        os.unlink(tmp_ogg_path)
        os.unlink(tmp_wav_path)
        
        return text.strip()
    except Exception as e:
        logger.error(f"Voice error: {e}")
        return ""


async def gpt_parse_expense(text: str):
    """Xarajat ma'lumotlarini tahlil qilish"""
    from nlp import parse_expense
    return parse_expense(text)