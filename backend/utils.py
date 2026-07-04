"""Phone encryption utilities using AES-256-CBC."""
import os
import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding


# Derive 32-byte key from SECRET_KEY
_SECRET = b"travel-system-secret-key-2024"
_KEY = hashlib.sha256(_SECRET).digest()


def _cipher():
    iv = os.urandom(16)
    return Cipher(algorithms.AES(_KEY), modes.CBC(iv)), iv


def encrypt_phone(phone: str) -> str:
    """Encrypt phone number to base64 string."""
    if not phone:
        return ""
    c, iv = _cipher()
    padder = padding.PKCS7(128).padder()
    data = padder.update(phone.encode()) + padder.finalize()
    enc = c.encryptor()
    encrypted = iv + enc.update(data) + enc.finalize()
    return base64.urlsafe_b64encode(encrypted).decode()


def decrypt_phone(encrypted: str) -> str:
    """Decrypt phone number from base64 string."""
    if not encrypted:
        return ""
    try:
        raw = base64.urlsafe_b64decode(encrypted.encode())
        iv, data = raw[:16], raw[16:]
        c = Cipher(algorithms.AES(_KEY), modes.CBC(iv)).decryptor()
        decrypted = c.update(data) + c.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        return (unpadder.update(decrypted) + unpadder.finalize()).decode()
    except Exception:
        return encrypted  # fallback: return as-is for legacy data


def mask_phone(phone: str) -> str:
    """Mask phone: 13582349127 -> 135****9127"""
    if len(phone) >= 7:
        return phone[:3] + "****" + phone[-4:]
    return phone
