DARK_STYLE = """
QMainWindow {
    background-color: #121212;
    color: #e0e0e0;
}

QWidget {
    background-color: #121212;
    color: #e0e0e0;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
}

QPushButton {
    background-color: #1f1f1f;
    border: 1px solid #333;
    border-radius: 4px;
    padding: 8px 16px;
    color: #e0e0e0;
}

QPushButton:hover {
    background-color: #333;
    border-color: #444;
}

QPushButton:pressed {
    background-color: #0d47a1;
}

QPushButton#actionButton {
    background-color: #0d47a1;
    font-weight: bold;
}

QLineEdit, QTextEdit {
    background-color: #1e1e1e;
    border: 1px solid #333;
    border-radius: 4px;
    padding: 6px;
    color: #e0e0e0;
}

QTableWidget {
    background-color: #1e1e1e;
    gridline-color: #333;
    border: 1px solid #333;
    color: #e0e0e0;
}

QHeaderView::section {
    background-color: #252525;
    padding: 4px;
    border: 1px solid #333;
    color: #e0e0e0;
}

QProgressBar {
    border: 1px solid #333;
    border-radius: 4px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #0d47a1;
}

QLabel#statusSafe {
    color: #4caf50;
    font-weight: bold;
}

QLabel#statusModified {
    color: #f44336;
    font-weight: bold;
}

QLabel#statusWarning {
    color: #ff9800;
}
"""
