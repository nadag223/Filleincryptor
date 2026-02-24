# 📁 File Explorer — Upload / Decrypted / Encrypted

A desktop GUI application built with Python and CustomTkinter for managing files across three dedicated folders, with password-based AES encryption powered by the `cryptography` library.

---

## ✨ Features

- **Three managed folders** — `Upload`, `Decrypted`, and `Encrypted`, created automatically on first run
- **Upload files** — Copy any file from your system into the Upload folder with one click
- **Encrypt files** — Encrypt files with a password using Fernet (AES-128) + PBKDF2 key derivation; encrypted files are saved as `.enc`
- **Decrypt files** — Decrypt `.enc` files back to the `Decrypted` folder using the original password
- **Delete files** — Remove files with a confirmation prompt
- **Open files** — Double-click any file to open it with its default system application
- **Right-click context menu** — Quick access to Open, Encrypt, Decrypt, and Delete actions
- **Toast notifications** — Non-intrusive status messages appear in the bottom-right corner
- **Cross-platform** — Works on Windows, macOS, and Linux

---

## 🗂️ Project Structure

```
project/
├── main.py            # Entry point — launches the app
├── gui.py             # FileExplorer GUI class (CustomTkinter)
├── incryption.py      # Inc class — encryption & decryption logic
├── Upload/            # Files waiting to be encrypted
├── Decrypted/         # Decrypted output files
└── Encrypted/         # Encrypted .enc files
```

---

## 📦 Requirements

- Python 3.8+
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter)
- [cryptography](https://pypi.org/project/cryptography/)

Install all dependencies:
```bash
pip install customtkinter cryptography
```

---

## 🚀 Getting Started

```bash
git clone <repository-url>
cd <project-folder>
pip install customtkinter cryptography
python main.py
```

---

## 🖥️ Usage

### Uploading a File
Click **"Upload File"** in the sidebar and select any file from your system. It will be copied into the `Upload` folder.

### Encrypting a File
1. Select a file in the `Upload` or `Decrypted` folder
2. Click **"Encrypt →"**
3. Enter a password when prompted
4. The encrypted file (`.enc`) will appear in the `Encrypted` folder

### Decrypting a File
1. Navigate to the **Encrypted** folder in the sidebar
2. Select a `.enc` file
3. Click **"← Decrypt"**
4. Enter the correct password
5. The decrypted file will appear in the `Decrypted` folder

### Opening a File
Double-click any file to open it with its default application.

### Deleting a File
Select a file and click **"Delete"** (or use the right-click menu). A confirmation dialog will appear before deletion.

---

## 🔒 Encryption Details

Encryption is handled by `incryption.py` using the `cryptography` library:

- **Algorithm:** Fernet symmetric encryption (AES-128-CBC + HMAC-SHA256)
- **Key derivation:** PBKDF2-HMAC-SHA256 with a random 16-byte salt and 390,000 iterations
- **Salt:** Generated randomly per file using `os.urandom(16)` and stored in the first 16 bytes of the `.enc` file
- **File format:** `[16-byte salt] + [Fernet-encrypted data]`

> ⚠️ **Important:** There is no password recovery. If you forget the password, the file cannot be decrypted.

---

## 🔐 Security Notes

- Passwords are entered via a masked dialog (`show="*"`) and are never stored on disk
- Each file gets a unique random salt, so the same file encrypted twice produces different output
- PBKDF2 with 390,000 iterations provides strong brute-force resistance
- If `incryption.py` is missing, files are copied without any encryption — ensure the module is present for secure use

---

## 📝 License

This project is provided as-is. Add your license information here.
