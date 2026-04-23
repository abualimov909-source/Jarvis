import aiosqlite
import asyncio
from datetime import date, datetime
from typing import List, Dict, Optional

DB_PATH = "bot_data.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Xarajatlar jadvali
        await db.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                description TEXT,
                expense_date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Vazifalar jadvali
        await db.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                due_date TEXT NOT NULL,
                is_completed INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.commit()
    print("Database initialized successfully")

async def add_expense(user_id: int, amount: float, category: str, description: str, expense_date: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO expenses (user_id, amount, category, description, expense_date) VALUES (?, ?, ?, ?, ?)",
            (user_id, amount, category, description, expense_date)
        )
        await db.commit()

async def get_daily_expenses(user_id: int, target_date: str) -> List[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT amount, category, description FROM expenses WHERE user_id = ? AND expense_date = ? ORDER BY created_at DESC",
            (user_id, target_date)
        )
        rows = await cursor.fetchall()
        return [{"amount": r[0], "category": r[1], "description": r[2]} for r in rows]

async def get_expense_stats(user_id: int, target_date: str) -> List[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT category, SUM(amount) as total FROM expenses WHERE user_id = ? AND expense_date = ? GROUP BY category",
            (user_id, target_date)
        )
        rows = await cursor.fetchall()
        return [{"category": r[0], "total": r[1]} for r in rows]

async def add_task(user_id: int, title: str, due_date: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO tasks (user_id, title, due_date) VALUES (?, ?, ?)",
            (user_id, title, due_date)
        )
        await db.commit()

async def get_tasks(user_id: int) -> List[Dict]:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, title, due_date, is_completed FROM tasks WHERE user_id = ? AND is_completed = 0 ORDER BY due_date ASC",
            (user_id,)
        )
        rows = await cursor.fetchall()
        return [{"id": r[0], "title": r[1], "due_date": r[2], "is_completed": r[3]} for r in rows]

async def complete_task(task_id: int, user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "UPDATE tasks SET is_completed = 1 WHERE id = ? AND user_id = ?",
            (task_id, user_id)
        )
        await db.commit()
        return cursor.rowcount > 0