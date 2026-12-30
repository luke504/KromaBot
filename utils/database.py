import sqlite3
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class Database:
    """Gestione database SQLite per persistenza affidabile"""
    
    def __init__(self, db_path: str = "bot_data/kromabot.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Inizializza le tabelle"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS user_preferences (
                    user_id INTEGER PRIMARY KEY,
                    num_colors INTEGER DEFAULT 6,
                    last_colors TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    lang TEXT DEFAULT 'it'
                )
            """)
            conn.commit()

    def get_lang(self, user_id: int, default: str = 'it') -> str:
        """Recupera la lingua preferita dall'utente"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT lang FROM user_preferences WHERE user_id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            return row[0] if row and row[0] else default

    def set_lang(self, user_id: int, lang: str):
        """Imposta la lingua preferita dall'utente"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO user_preferences (user_id, lang, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id) DO UPDATE SET
                    lang = excluded.lang,
                    updated_at = CURRENT_TIMESTAMP
            """, (user_id, lang))
            conn.commit()
            
    def get_num_colors(self, user_id: int, default: int = 6) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT num_colors FROM user_preferences WHERE user_id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            return row[0] if row else default
    
    def set_num_colors(self, user_id: int, num_colors: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO user_preferences (user_id, num_colors, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (user_id, num_colors))
            conn.commit()
    
    def get_last_colors(self, user_id: int) -> list:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT last_colors FROM user_preferences WHERE user_id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            if row and row[0]:
                colors = json.loads(row[0])
                return [tuple(int(c) for c in color) for color in colors]
            return []
    
    def set_last_colors(self, user_id: int, colors: list):
        colors_json = json.dumps([list(c) for c in colors])
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO user_preferences (user_id, last_colors, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id) DO UPDATE SET
                    last_colors = excluded.last_colors,
                    updated_at = CURRENT_TIMESTAMP
            """, (user_id, colors_json))
            conn.commit()

    def get_all_preferences(self) -> list:
        """Restituisce tutte le preferenze come (user_id, num_colors, last_colors)"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT user_id, num_colors, last_colors FROM user_preferences"
            )
            rows = []
            for user_id, num_colors, last_colors in cursor.fetchall():
                colors = []
                if last_colors:
                    try:
                        colors = [tuple(int(c) for c in color) for color in json.loads(last_colors)]
                    except Exception as e:
                        logger.error(f"Errore parsing last_colors per {user_id}: {e}")
                rows.append((user_id, num_colors, colors))
            return rows