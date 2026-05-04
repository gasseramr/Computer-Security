import os
import csv
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QTableWidget, 
                             QTableWidgetItem, QProgressBar, QComboBox, QMessageBox,
                             QHeaderView)
from PySide6.QtCore import Qt, QThread, Signal
from core.hashing import HashingManager
from core.scanner import Scanner
from core.verifier import Verifier
from storage.database import DatabaseManager
from ui.styles import DARK_STYLE

class ScanWorker(QThread):
    progress = Signal(int, int)
    finished = Signal(dict)

    def __init__(self, scanner, path, mode="verify", algorithm="SHA-256"):
        super().__init__()
        self.scanner = scanner
        self.path = path
        self.mode = mode
        self.algorithm = algorithm

    def run(self):
        if self.mode == "verify":
            report = self.scanner.scan_directory(self.path, self.progress.emit)
            self.finished.emit(report)
        else:
            self.scanner.bulk_generate_hashes(self.path, self.algorithm, self.progress.emit)
            self.finished.emit({})

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db_manager = DatabaseManager()
        self.scanner = Scanner(self.db_manager)
        self.verifier = Verifier(self.db_manager)
        
        self.setWindowTitle("Secure File Integrity Checker")
        self.resize(1000, 700)
        self.setStyleSheet(DARK_STYLE)
        
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Header
        header = QLabel("Secure File Integrity Checker")
        header.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(header)

        # Controls
        controls_layout = QHBoxLayout()
        
        self.btn_select_file = QPushButton("Select File")
        self.btn_select_file.clicked.connect(self.select_file)
        
        self.btn_select_folder = QPushButton("Select Folder")
        self.btn_select_folder.clicked.connect(self.select_folder)
        
        self.algo_combo = QComboBox()
        self.algo_combo.addItems(["SHA-256", "SHA-512", "MD5"])
        self.algo_combo.currentTextChanged.connect(self.check_algo_warning)
        
        controls_layout.addWidget(self.btn_select_file)
        controls_layout.addWidget(self.btn_select_folder)
        controls_layout.addWidget(QLabel("Algorithm:"))
        controls_layout.addWidget(self.algo_combo)
        controls_layout.addStretch()
        
        layout.addLayout(controls_layout)

        # Actions
        actions_layout = QHBoxLayout()
        
        self.btn_hash = QPushButton("Generate Hash")
        self.btn_hash.setObjectName("actionButton")
        self.btn_hash.clicked.connect(self.generate_hash)
        
        self.btn_verify = QPushButton("Verify Integrity")
        self.btn_verify.setObjectName("actionButton")
        self.btn_verify.clicked.connect(self.verify_integrity)
        
        self.btn_scan = QPushButton("Scan Folder")
        self.btn_scan.setObjectName("actionButton")
        self.btn_scan.clicked.connect(self.scan_folder)

        self.btn_export = QPushButton("Export CSV")
        self.btn_export.clicked.connect(self.export_csv)
        
        actions_layout.addWidget(self.btn_hash)
        actions_layout.addWidget(self.btn_verify)
        actions_layout.addWidget(self.btn_scan)
        actions_layout.addWidget(self.btn_export)
        
        layout.addLayout(actions_layout)

        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        # Status Label
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        # Table
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["File Name", "Status", "Algorithm", "Path"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        self.current_path = ""

    def select_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select File")
        if file_path:
            self.current_path = file_path
            self.status_label.setText(f"Selected: {file_path}")

    def select_folder(self):
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder_path:
            self.current_path = folder_path
            self.status_label.setText(f"Selected: {folder_path}")

    def check_algo_warning(self, algo):
        if algo == "MD5":
            QMessageBox.warning(self, "Security Warning", HashingManager.get_md5_warning())

    def generate_hash(self):
        if not self.current_path:
            return QMessageBox.warning(self, "Error", "Please select a file or folder first.")

        algo = self.algo_combo.currentText()
        if os.path.isfile(self.current_path):
            hash_val = HashingManager.calculate_hash(self.current_path, algo)
            if hash_val:
                self.db_manager.upsert_hash(os.path.basename(self.current_path), self.current_path, hash_val, algo)
                self.add_table_row(os.path.basename(self.current_path), "✅ Hash Generated", algo, self.current_path)
                self.status_label.setText("Hash generated and stored.")
        else:
            self.run_worker(self.current_path, "hash", algo)

    def verify_integrity(self):
        if not self.current_path or not os.path.isfile(self.current_path):
            return QMessageBox.warning(self, "Error", "Please select a file to verify.")

        is_intact, message = self.verifier.verify_file(self.current_path)
        status = "✅ Safe" if is_intact else "❌ Modified"
        self.add_table_row(os.path.basename(self.current_path), status, "-", self.current_path)
        self.status_label.setText(message)

    def scan_folder(self):
        if not self.current_path or not os.path.isdir(self.current_path):
            return QMessageBox.warning(self, "Error", "Please select a folder to scan.")
        self.run_worker(self.current_path, "verify")

    def run_worker(self, path, mode, algo="SHA-256"):
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.btn_scan.setEnabled(False)
        self.btn_hash.setEnabled(False)

        self.worker = ScanWorker(self.scanner, path, mode, algo)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.on_scan_finished)
        self.worker.start()

    def update_progress(self, current, total):
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)

    def on_scan_finished(self, report):
        self.progress_bar.setVisible(False)
        self.btn_scan.setEnabled(True)
        self.btn_hash.setEnabled(True)
        
        if report:
            self.table.setRowCount(0)
            for f in report["intact"]: self.add_table_row(os.path.basename(f), "✅ Intact", "-", f)
            for f in report["modified"]: self.add_table_row(os.path.basename(f), "❌ Modified", "-", f)
            for f in report["missing"]: self.add_table_row(os.path.basename(f), "⚠️ Missing", "-", f)
            for f in report["new"]: self.add_table_row(os.path.basename(f), "🆕 New", "-", f)
            self.status_label.setText("Scan complete.")
        else:
            self.status_label.setText("Bulk hashing complete.")

    def add_table_row(self, name, status, algo, path):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(name))
        self.table.setItem(row, 1, QTableWidgetItem(status))
        self.table.setItem(row, 2, QTableWidgetItem(algo))
        self.table.setItem(row, 3, QTableWidgetItem(path))

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "", "CSV Files (*.csv)")
        if path:
            with open(path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["File Name", "Status", "Algorithm", "Path"])
                for r in range(self.table.rowCount()):
                    row_data = [self.table.item(r, c).text() for c in range(self.table.columnCount())]
                    writer.writerow(row_data)
            QMessageBox.information(self, "Success", f"Report exported to {path}")
