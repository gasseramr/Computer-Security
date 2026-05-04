import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow
from core.logger import setup_logger

def main():
    # Setup logging
    logger = setup_logger()
    logger.info("Application starting...")

    # Initialize UI
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    try:
        sys.exit(app.exec())
    except Exception as e:
        logger.critical(f"Application crashed: {e}")

if __name__ == "__main__":
    main()
