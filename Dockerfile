import sqlite3
import uuid
from typing import Optional


class DatabaseManager:
    DB_PATH = "quiz.db"

    def get_conn(self):
        conn = sqlite3.connect(self.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    phone TEXT UNIQUE NOT NULL,
                    score INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT (datetime('now'))
                )
            """)
            conn.commit()
        print("✅ Database initialized")

    def phone_exists(self, phone: str) -> bool:
        with self.get_conn() as conn:
            row = conn.execute("SELECT 1 FROM users WHERE phone = ?", (phone,)).fetchone()
            return row is not None

    def create_user(self, name: str, phone: str) -> str:
        user_id = str(uuid.uuid4())
        with self.get_conn() as conn:
            conn.execute(
                "INSERT INTO users (id, name, phone, score) VALUES (?, ?, ?, 0)",
                (user_id, name, phone),
            )
            conn.commit()
        return user_id

    def get_user(self, user_id: str) -> Optional[dict]:
        with self.get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    def add_score(self, user_id: str, points: int):
        with self.get_conn() as conn:
            conn.execute(
                "UPDATE users SET score = score + ? WHERE id = ?",
                (points, user_id),
            )
            conn.commit()

    def reset_scores(self):
        """Zero out scores but keep users (not used for full reset)"""
        with self.get_conn() as conn:
            conn.execute("UPDATE users SET score = 0")
            conn.commit()

    def delete_all_users(self):
        """Delete ALL users from the database — complete wipe"""
        with self.get_conn() as conn:
            conn.execute("DELETE FROM users")
            conn.commit()
        print("🗑️ All users deleted from database")

    def get_leaderboard(self, limit: int = 10) -> list[dict]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT id, name, score FROM users ORDER BY score DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [{"rank": i + 1, **dict(r)} for i, r in enumerate(rows)]

    def get_all_users(self) -> list[dict]:
        with self.get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM users ORDER BY score DESC"
            ).fetchall()
            return [dict(r) for r in rows]
