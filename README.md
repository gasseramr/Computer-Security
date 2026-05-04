# Secure File Integrity Checker

A production-quality Python application designed to verify file integrity using cryptographic hash functions. Built with security and performance in mind.

## 🚀 Features

- **Cryptographic Hashing**: Supports SHA-256 (default), SHA-512, and MD5 (with security warnings).
- **Modern UI**: Dark-mode professional interface built with PySide6.
- **Bulk Scanning**: Efficiently scan entire directories using multi-threading.
- **Integrity Verification**: Compare current file states against stored hash records.
- **SQLite Storage**: Persistent and secure storage for hash records.
- **Logging**: Comprehensive logging of all actions and security events.
- **Exporting**: Export scan reports as CSV files.
- **Real-time Monitoring**: (Underlying core support) for file system changes.

## 📁 Project Structure

```
/project
  /ui             # PySide6 GUI modules and styles
  /core           # Business logic: hashing, scanning, verification
  /storage        # SQLite database management
  /logs           # Application logs
  /tests          # Unit tests
  main.py         # Application entry point
```

## 🛠️ Setup Instructions

1. **Prerequisites**: Ensure you have Python 3.8+ installed.
2. **Set Up Virtual Environment** (Recommended):
   ```bash
   py -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Run the Application**:
   ```bash
   python main.py
   ```

## 📖 How to Use

1. **Generate Hashes**: Select a file or folder, choose an algorithm, and click "Generate Hash". This saves the "known good" state to the database.
2. **Verify Integrity**: Select a file and click "Verify Integrity". The system will re-calculate the hash and compare it with the stored version.
3. **Scan Folder**: Select a folder and click "Scan Folder". The system will identify:
   - ✅ **Intact**: Files that haven't changed.
   - ❌ **Modified**: Files that have been tampered with or corrupted.
   - ⚠️ **Missing**: Files that were previously hashed but are now gone.
   - 🆕 **New**: Files that haven't been hashed yet.
4. **Export Results**: Use the "Export CSV" button to save the current table results.

## 🛡️ Security Considerations

- **Secure Hashing**: SHA-256 is the default recommended algorithm.
- **Chunked Reading**: Large files are read in chunks to prevent memory overflow and handle files of any size.
- **Warning System**: MD5 usage triggers a security warning due to its cryptographic vulnerabilities.

## 🧪 Testing

Run unit tests using:
```bash
py -m unittest discover tests
```

---
*Developed by a Eng.Gasser Amr Software Engineer & Cybersecurity .*
