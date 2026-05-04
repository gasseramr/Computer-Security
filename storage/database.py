import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional

class DatabaseManager:
    """
    Handles SQLite database operations for storing and retrieving file hash records.
    """
    
    def __init__(self, db_path: str = "storage/hashes.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the database schema."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS file_hashes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_name TEXT NOT NULL,
                    file_path TEXT NOT NULL UNIQUE,
                    hash_value TEXT NOT NULL,
                    algorithm TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def upsert_hash(self, file_name: str, file_path: str, hash_value: str, algorithm: str):
        """Inserts or updates a file hash record."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO file_hashes (file_name, file_path, hash_value, algorithm, timestamp)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(file_path) DO UPDATE SET
                    hash_value = excluded.hash_value,
                    algorithm = excluded.algorithm,
                    timestamp = excluded.timestamp
            """, (file_name, file_path, hash_value, algorithm, datetime.now().isoformat()))
            conn.commit()

    def get_hash_record(self, file_path: str) -> Optional[Dict]:
        """Retrieves a hash record for a specific file path."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM file_hashes WHERE file_path = ?", (file_path,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_records(self) -> List[Dict]:
        """Retrieves all hash records."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM file_hashes")
            return [dict(row) for row in cursor.fetchall()]

    def delete_record(self, file_path: str):
        """Deletes a hash record."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM file_hashes WHERE file_path = ?", (file_path,))
            conn.commit()

    def clear_all(self):
        """Clears all records from the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM file_hashes")
            conn.commit()
