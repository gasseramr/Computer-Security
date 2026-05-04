import time
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from core.verifier import Verifier
from storage.database import DatabaseManager

class IntegrityHandler(FileSystemEventHandler):
    """
    Handles file system events and triggers integrity checks.
    """
    def __init__(self, verifier: Verifier, callback: callable = None):
        self.verifier = verifier
        self.callback = callback
        self.logger = logging.getLogger("SecureFileChecker.Monitor")

    def on_modified(self, event):
        if not event.is_directory:
            self.logger.info(f"File modified: {event.src_path}")
            is_intact, message = self.verifier.verify_file(event.src_path)
            if not is_intact:
                self.logger.warning(f"Integrity breach detected: {event.src_path} - {message}")
            if self.callback:
                self.callback(event.src_path, is_intact, message)

class RealTimeMonitor:
    """
    Monitors directories for changes in real-time.
    """
    def __init__(self, db_manager: DatabaseManager, callback: callable = None):
        self.verifier = Verifier(db_manager)
        self.observer = Observer()
        self.handler = IntegrityHandler(self.verifier, callback)
        self.logger = logging.getLogger("SecureFileChecker.Monitor")

    def start(self, path: str):
        """Starts monitoring a path."""
        self.observer.schedule(self.handler, path, recursive=True)
        self.observer.start()
        self.logger.info(f"Started monitoring: {path}")

    def stop(self):
        """Stops the monitor."""
        self.observer.stop()
        self.observer.join()
        self.logger.info("Stopped monitoring.")
