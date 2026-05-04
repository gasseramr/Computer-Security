import os
import logging
from typing import Dict, Tuple
from core.hashing import HashingManager
from storage.database import DatabaseManager

class Verifier:
    """
    Verifies file integrity by comparing current hashes with stored hashes.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.logger = logging.getLogger("SecureFileChecker.Verifier")

    def verify_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Verifies a single file's integrity.
        
        Returns:
            Tuple[bool, str]: (Success, Message)
        """
        record = self.db_manager.get_hash_record(file_path)
        if not record:
            return False, "No hash record found for this file."

        if not os.path.exists(file_path):
            return False, "File no longer exists on disk."

        current_hash = HashingManager.calculate_hash(file_path, record['algorithm'])
        if current_hash is None:
            return False, "Error calculating current hash."

        if current_hash == record['hash_value']:
            return True, "File is intact."
        else:
            return False, "File has been modified!"
