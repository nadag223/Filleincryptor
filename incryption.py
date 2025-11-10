import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.fernet import Fernet
import base64

class Inc:
    def __init__(self):
        pass

    @staticmethod
    def derive_key(password: str, salt: bytes) -> bytes:
        """ממיר סיסמה למפתח הצפנה אמיתי (bytes)"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=390000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key

    @staticmethod
    def encrypt_file(input_path: str, password: str):
        if not password or password.strip() == "":
            raise ValueError("No password provided")
        salt = os.urandom(16)
        key = Inc.derive_key(password, salt)
        fernet = Fernet(key)
        with open(input_path, "rb") as f:
            data = f.read()
        encrypted = fernet.encrypt(data)
        os.makedirs("encrypted", exist_ok=True)
        output_path = os.path.join("encrypted", os.path.basename(input_path) + ".enc")
        with open(output_path, "wb") as f:
            f.write(salt + encrypted)
        return True

    @staticmethod
    def decrypt_file(input_path: str, password: str):
        with open(input_path, "rb") as f:
            salt = f.read(16)
            encrypted = f.read()

        key = Inc.derive_key(password, salt)
        fernet = Fernet(key)
        decrypted = fernet.decrypt(encrypted)

        os.makedirs("decrypted", exist_ok=True)
        output_name = os.path.basename(input_path).replace(".enc", "")
        output_path = os.path.join("decrypted", output_name)

        with open(output_path, "wb") as f:
            f.write(decrypted)

        return True

