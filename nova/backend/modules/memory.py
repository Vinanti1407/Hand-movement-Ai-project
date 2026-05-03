"""Personal Memory System - Stores user preferences and habits."""

import json
import sqlite3
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional


class MemorySystem:
    """Manages user preferences, habits, and personal data using SQLite."""

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            data_dir = Path.home() / ".nova"
            data_dir.mkdir(exist_ok=True)
            db_path = str(data_dir / "memory.db")

        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """Initialize the SQLite database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT UNIQUE NOT NULL,
                value TEXT NOT NULL,
                category TEXT DEFAULT 'general',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS habits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                app_name TEXT,
                day_of_week INTEGER,
                hour INTEGER,
                frequency INTEGER DEFAULT 1,
                last_triggered TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                details TEXT,
                language TEXT DEFAULT 'en',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                remind_at TIMESTAMP NOT NULL,
                is_completed INTEGER DEFAULT 0,
                language TEXT DEFAULT 'en',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                priority TEXT DEFAULT 'medium',
                is_completed INTEGER DEFAULT 0,
                due_date TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        conn.close()

    def store_preference(self, key: str, value: str, category: str = "general") -> dict:
        """Store or update a user preference."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """INSERT OR REPLACE INTO preferences (key, value, category, updated_at)
               VALUES (?, ?, ?, ?)""",
            (key, value, category, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        return {"success": True, "message": f"Remembered: {key} = {value}"}

    def get_preference(self, key: str) -> Optional[str]:
        """Retrieve a stored preference."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM preferences WHERE key = ?", (key,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None

    def get_all_preferences(self) -> list:
        """Get all stored preferences."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT key, value, category FROM preferences ORDER BY updated_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [{"key": r[0], "value": r[1], "category": r[2]} for r in rows]

    def log_activity(self, action: str, details: str = "", language: str = "en"):
        """Log a user activity for habit tracking."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO activity_log (action, details, language) VALUES (?, ?, ?)",
            (action, details, language),
        )
        conn.commit()
        conn.close()

        # Update habit tracking
        self._update_habit(action)

    def _update_habit(self, action: str):
        """Update habit frequency tracking."""
        now = datetime.now()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """SELECT id, frequency FROM habits
               WHERE action = ? AND day_of_week = ? AND hour = ?""",
            (action, now.weekday(), now.hour),
        )
        row = cursor.fetchone()

        if row:
            cursor.execute(
                "UPDATE habits SET frequency = ?, last_triggered = ? WHERE id = ?",
                (row[1] + 1, now.isoformat(), row[0]),
            )
        else:
            cursor.execute(
                """INSERT INTO habits (action, day_of_week, hour, last_triggered)
                   VALUES (?, ?, ?, ?)""",
                (action, now.weekday(), now.hour, now.isoformat()),
            )

        conn.commit()
        conn.close()

    def get_predictions(self) -> list:
        """Get predicted actions based on habits."""
        now = datetime.now()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """SELECT action, app_name, frequency FROM habits
               WHERE day_of_week = ? AND hour = ? AND frequency >= 3
               ORDER BY frequency DESC LIMIT 5""",
            (now.weekday(), now.hour),
        )
        rows = cursor.fetchall()
        conn.close()

        return [
            {"action": r[0], "app_name": r[1], "frequency": r[2]}
            for r in rows
        ]

    def add_reminder(self, message: str, remind_at: str, language: str = "en") -> dict:
        """Add a new reminder.

        Args:
            message: Reminder message
            remind_at: ISO format datetime string or time like "7 PM"
            language: Language code
        """
        # Parse time
        try:
            if ":" in remind_at:
                remind_time = datetime.fromisoformat(remind_at)
            else:
                # Try to parse time like "7 PM"
                remind_time = self._parse_time(remind_at)
        except (ValueError, TypeError):
            remind_time = datetime.now() + timedelta(hours=1)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reminders (message, remind_at, language) VALUES (?, ?, ?)",
            (message, remind_time.isoformat(), language),
        )
        conn.commit()
        reminder_id = cursor.lastrowid
        conn.close()

        return {
            "success": True,
            "id": reminder_id,
            "message": f"Reminder set: {message} at {remind_time.strftime('%I:%M %p')}",
        }

    def get_pending_reminders(self) -> list:
        """Get all pending (not completed) reminders."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """SELECT id, message, remind_at, language FROM reminders
               WHERE is_completed = 0 ORDER BY remind_at""",
        )
        rows = cursor.fetchall()
        conn.close()
        return [
            {"id": r[0], "message": r[1], "remind_at": r[2], "language": r[3]}
            for r in rows
        ]

    def get_due_reminders(self) -> list:
        """Get reminders that are due now."""
        now = datetime.now().isoformat()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """SELECT id, message, remind_at, language FROM reminders
               WHERE is_completed = 0 AND remind_at <= ?""",
            (now,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [
            {"id": r[0], "message": r[1], "remind_at": r[2], "language": r[3]}
            for r in rows
        ]

    def complete_reminder(self, reminder_id: int):
        """Mark a reminder as completed."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE reminders SET is_completed = 1 WHERE id = ?", (reminder_id,)
        )
        conn.commit()
        conn.close()

    def add_task(self, title: str, description: str = "", priority: str = "medium") -> dict:
        """Add a new task."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, priority) VALUES (?, ?, ?)",
            (title, description, priority),
        )
        conn.commit()
        task_id = cursor.lastrowid
        conn.close()
        return {"success": True, "id": task_id, "message": f"Task added: {title}"}

    def get_tasks(self, include_completed: bool = False) -> list:
        """Get all tasks."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if include_completed:
            cursor.execute("SELECT id, title, description, priority, is_completed FROM tasks ORDER BY created_at DESC")
        else:
            cursor.execute("SELECT id, title, description, priority, is_completed FROM tasks WHERE is_completed = 0 ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [
            {"id": r[0], "title": r[1], "description": r[2], "priority": r[3], "completed": bool(r[4])}
            for r in rows
        ]

    def get_activity_log(self, limit: int = 50) -> list:
        """Get recent activity log."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT action, details, language, timestamp FROM activity_log ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [
            {"action": r[0], "details": r[1], "language": r[2], "timestamp": r[3]}
            for r in rows
        ]

    def _parse_time(self, time_str: str) -> datetime:
        """Parse a time string like '7 PM' into a datetime."""
        time_str = time_str.strip().upper()
        now = datetime.now()

        # Try parsing common formats
        for fmt in ["%I %p", "%I:%M %p", "%H:%M"]:
            try:
                parsed = datetime.strptime(time_str, fmt)
                result = now.replace(
                    hour=parsed.hour, minute=parsed.minute, second=0, microsecond=0
                )
                if result < now:
                    result += timedelta(days=1)
                return result
            except ValueError:
                continue

        # Default: 1 hour from now
        return now + timedelta(hours=1)
