import base64
import hashlib
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC


class SecurityEngine:
    def __init__(self, master_password: str):
        self.master_password = master_password
        self._fernet = self._create_fernet()

    def _create_fernet(self) -> Fernet:
        salt = b'keynest_salt_fixed_2024'
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.master_password.encode()))
        return Fernet(key)

    def encrypt(self, plaintext: str) -> str:
        encrypted = self._fernet.encrypt(plaintext.encode())
        return base64.urlsafe_b64encode(encrypted).decode()

    def decrypt(self, encrypted_text: str) -> str:
        encrypted_bytes = base64.urlsafe_b64decode(encrypted_text.encode())
        decrypted = self._fernet.decrypt(encrypted_bytes)
        return decrypted.decode()

    def verify_master_password(self, test_password: str) -> bool:
        try:
            test_engine = SecurityEngine(test_password)
            test_engine._fernet.encrypt("test")
            return True
        except:
            return False
