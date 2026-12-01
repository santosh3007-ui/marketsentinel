"""
SQLite-based Key-Value Cache with TTL (Time To Live).
Prevents repeated API calls, avoids rate limits, and speeds up analysis.
"""
import sqlite3
import json
import time
import threading
from typing import Optional, Any
from pathlib import Path
import numpy as np
from config.settings import CACHE_DB_PATH, CACHE_TTL_SECONDS

class SafeJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.bool_, bool)):
            return bool(obj)
        if isinstance(obj, (np.integer, int)):
            return int(obj)
        if isinstance(obj, (np.floating, float)):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)

class CacheManager:
    def __init__(self, db_path: Path = CACHE_DB_PATH, default_ttl: int = CACHE_TTL_SECONDS):
        self.db_path = db_path
        self.default_ttl = default_ttl
        self._lock = threading.Lock()
        self._init_db()

    def _init_db(self):
        with self._lock, sqlite3.connect(self.db_path, timeout=15.0) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache_store (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    expires_at REAL NOT NULL
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_expires ON cache_store(expires_at)")
            conn.commit()

    def get(self, key: str) -> Optional[Any]:
        now = time.time()
        try:
            with self._lock, sqlite3.connect(self.db_path, timeout=15.0) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value, expires_at FROM cache_store WHERE key = ?", (key,))
                row = cursor.fetchone()
                if row:
                    val_str, expires_at = row
                    if expires_at > now:
                        return json.loads(val_str)
                    else:
                        cursor.execute("DELETE FROM cache_store WHERE key = ?", (key,))
                        conn.commit()
        except Exception:
            return None
        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        ttl = ttl if ttl is not None else self.default_ttl
        expires_at = time.time() + ttl
        try:
            val_str = json.dumps(value, cls=SafeJSONEncoder)
            with self._lock, sqlite3.connect(self.db_path, timeout=15.0) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO cache_store (key, value, expires_at)
                    VALUES (?, ?, ?)
                """, (key, val_str, expires_at))
                conn.commit()
        except Exception:
            pass

    def clear(self):
        try:
            with self._lock, sqlite3.connect(self.db_path, timeout=15.0) as conn:
                conn.execute("DELETE FROM cache_store")
                conn.commit()
        except Exception:
            pass

cache = CacheManager()
