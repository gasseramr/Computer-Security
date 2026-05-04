import hashlib
import os
from typing import Optional

class HashingManager:
    """
    Handles cryptographic hashing operations for files.
    Supports SHA-256 (default), SHA-512, and MD5 (with warning).
    """
    
    SUPPORTED_ALGORITHMS = {
        "SHA-256": hashlib.sha256,
        "SHA-512": hashlib.sha512,
        "MD5": hashlib.md5
    }

    @staticmethod
    def calculate_hash(file_path: str, algorithm: str = "SHA-256", chunk_size: int = 8192) -> Optional[str]:
        """
        Calculates the hash of a file using the specified algorithm.
        
        Args:
            file_path (str): Path to the file.
            algorithm (str): The hash algorithm to use (SHA-256, SHA-512, MD5).
            chunk_size (int): Size of chunks to read from the file.
            
        Returns:
            str: The hexadecimal hash value, or None if an error occurred.
        """
        if algorithm not in HashingManager.SUPPORTED_ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        hash_func = HashingManager.SUPPORTED_ALGORITHMS[algorithm]()

        try:
            with open(file_path, "rb") as f:
                while chunk := f.read(chunk_size):
                    hash_func.update(chunk)
            return hash_func.hexdigest()
        except Exception as e:
            # This should be logged in a real application
            print(f"Error hashing file {file_path}: {e}")
            return None

    @staticmethod
    def get_md5_warning() -> str:
        """Returns a security warning for using MD5."""
        return "WARNING: MD5 is cryptographically broken and should only be used for legacy compatibility or non-security purposes."
