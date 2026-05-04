import os
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Callable
from core.hashing import HashingManager
from storage.database import DatabaseManager
from core.verifier import Verifier

class Scanner:
    """
    Scans directories and verifies integrity of all contained files.
    """
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.verifier = Verifier(db_manager)
        self.logger = logging.getLogger("SecureFileChecker.Scanner")

    def scan_directory(self, directory_path: str, progress_callback: Callable[[int, int], None] = None) -> Dict[str, List[str]]:
        """
        Scans a directory and returns a report of changes.
        
        Args:
            directory_path (str): Path to scan.
            progress_callback (callable): Optional callback for progress updates (current, total).
            
        Returns:
            Dict: Report containing 'intact', 'modified', 'missing', and 'new' files.
        """
        report = {
            "intact": [],
            "modified": [],
            "missing": [],
            "new": []
        }

        # Get all files currently in the directory
        current_files = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                current_files.append(os.path.join(root, file))

        total_files = len(current_files)
        
        # Get all stored records for this directory (or prefix)
        all_records = self.db_manager.get_all_records()
        records_map = {r['file_path']: r for r in all_records if r['file_path'].startswith(directory_path)}
        
        # Identify missing files
        for stored_path in records_map:
            if not os.path.exists(stored_path):
                report["missing"].append(stored_path)

        # Verify existing files using multi-threading
        with ThreadPoolExecutor() as executor:
            futures = []
            for i, file_path in enumerate(current_files):
                if file_path in records_map:
                    # File exists in DB, verify it
                    futures.append(executor.submit(self.verifier.verify_file, file_path))
                else:
                    # New file
                    report["new"].append(file_path)

            for i, future in enumerate(as_completed(futures)):
                # Note: This doesn't preserve order, but that's fine for the report
                # We need to link the result back to the file path.
                # Let's adjust to submit tuples.
                pass

        # Re-implementing with proper mapping
        with ThreadPoolExecutor() as executor:
            future_to_file = {executor.submit(self.verifier.verify_file, f): f for f in current_files if f in records_map}
            
            processed_count = 0
            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    is_intact, message = future.result()
                    if is_intact:
                        report["intact"].append(file_path)
                    else:
                        if "modified" in message:
                            report["modified"].append(file_path)
                except Exception as e:
                    self.logger.error(f"Error scanning {file_path}: {e}")
                
                processed_count += 1
                if progress_callback:
                    progress_callback(processed_count, total_files)

        return report

    def bulk_generate_hashes(self, directory_path: str, algorithm: str = "SHA-256", progress_callback: Callable[[int, int], None] = None):
        """Generates and stores hashes for all files in a directory."""
        files_to_hash = []
        for root, _, files in os.walk(directory_path):
            for file in files:
                files_to_hash.append(os.path.join(root, file))

        total_files = len(files_to_hash)
        
        with ThreadPoolExecutor() as executor:
            future_to_file = {executor.submit(HashingManager.calculate_hash, f, algorithm): f for f in files_to_hash}
            
            processed_count = 0
            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    hash_val = future.result()
                    if hash_val:
                        self.db_manager.upsert_hash(os.path.basename(file_path), file_path, hash_val, algorithm)
                except Exception as e:
                    self.logger.error(f"Error hashing {file_path}: {e}")
                
                processed_count += 1
                if progress_callback:
                    progress_callback(processed_count, total_files)
