import re
from enum import Enum
from datetime import date, timedelta
from typing import Optional, Dict

class Intent(Enum):
    EXPENSE = "expense"
    TASK = "task"
    GENERAL = "general"

CATEGORIES = {
    "food": ["ovqat", "taom", "non", "osh", "kafe", "restoran", "burger", "kebab"],
    "transport": ["taxi", "avtobus", "metro", "mashina", "bensin", "yoqilg'i", "yandex"],
    "shopping": ["xarid", "kiyim", "do'kon", "magazin", "sotib", "olmoq"],
    "health": ["dori", "shifokor", "kasalxona", "sog'liq", "davolanish"],
    "education": ["kitob", "kurs", "maktab", "o'qish", "universitet"],
    "entertainment": ["kino", "o'yin", "sayohat", "dam olish", "restoran"],
    "utilities": ["elektr", "gaz", "suv", "internet", "telefon", "kommunal"],
    "personal": ["soch", "sartarosh", "kiyim", "galstuk"],
    "other": ["boshqa", "turli"]
}

def detect_category(text: str) -> str:
    text_lower = text.lower()
    for cat, keywords in CATEGORIES.items():
        for kw in keywords:
            if kw in text_lower:
                return cat
    return "other"

def parse_expense(text: str) -> Optional[Dict]:
    """Xarajatni matndan ajratib olish"""
    text_lower = text.lower()
    
    # Naqshlar
    patterns = [
        r'(\d+(?:\.\d+)?)\s*(?:so\'m|som|ming|тыс|тысяч)?\s*(.+)',
        r'(\d+(?:\.\d+)?)\s*(?:ming|тыс)\s*(.+)',
        r'(\d+(?:\.\d+)?)k\s*(.+)',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            amount = float(match.group(1))
            if 'ming' in text_lower or 'тыс' in text_lower or 'k' in text_lower:
                amount *= 1000
            description = match.group(2).strip()
            category = detect_category(description)
            return {
                "amount": amount,
                "category": category,
                "description": description,
                "date": date.today().isoformat()
            }
    
    return None

def parse_task(text: str) -> Optional[Dict]:
    """Vazifani matndan ajratib olish"""
    text_lower = text.lower()
    today = date.today()
    
    # Sanani aniqlash
    due_date = today.isoformat()
    
    if 'bugun' in text_lower or 'today' in text_lower:
        due_date = today.isoformat()
        title = re.sub(r'(bugun|today)\s*', '', text).strip()
    elif 'ertaga' in text_lower or 'tomorrow' in text_lower:
        due_date = (today + timedelta(days=1)).isoformat()
        title = re.sub(r'(ertaga|tomorrow)\s*', '', text).strip()
    else:
        # DD.MM.YYYY formatini aniqlash
        date_match = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', text)
        if date_match:
            try:
                due_date = f"{date_match.group(3)}-{date_match.group(2)}-{date_match.group(1)}"
                title = re.sub(r'\d{1,2}\.\d{1,2}\.\d{4}', '', text).strip()
            except:
                title = text
        else:
            title = text
    
    if title and len(title) > 3:
        return {
            "title": title[:100],
            "due_date": due_date
        }
    
    return None

def classify_intent(text: str) -> Intent:
    """Matnning maqsadini aniqlash"""
    text_lower = text.lower()
    
    # Xarajat so'zlari
    expense_words = ['sarfladim', 'pul', 'sum', 'to\'ladim', 'sotib', 'oldim', 'xarajat', 'so\'m', 'taxi', 'ovqat']
    if any(word in text_lower for word in expense_words) and re.search(r'\d+', text):
        return Intent.EXPENSE
    
    # Vazifa so'zlari
    task_words = ['vazifa', 'kerak', 'qilishim', 'bajarish', 'bugun', 'ertaga', 'keyin', 'eslatma']
    if any(word in text_lower for word in task_words):
        return Intent.TASK
    
    return Intent.GENERAL