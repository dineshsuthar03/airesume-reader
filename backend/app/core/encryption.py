"""
Encryption Utilities

Handles encryption and decryption of sensitive data like API keys.
Uses Fernet (symmetric encryption) from cryptography library.
"""

from cryptography.fernet import Fernet
from app.core.config import get_settings
import base64
import hashlib

settings = get_settings()


def _get_encryption_key():
    """
    Derive encryption key from SECRET_KEY.

    Uses SHA256 hash of SECRET_KEY to generate a 32-byte key,
    then base64 encodes it for Fernet compatibility.

    Returns:
        bytes: Base64-encoded encryption key
    """
    # Use first 32 bytes of SHA256 hash of SECRET_KEY
    key = hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return base64.urlsafe_b64encode(key)


def encrypt_api_key(api_key: str) -> str:
    """
    Encrypt an API key for secure storage.

    Args:
        api_key: Plain text API key

    Returns:
        str: Encrypted API key as base64 string
    """
    if not api_key:
        return ""

    fernet = Fernet(_get_encryption_key())
    encrypted = fernet.encrypt(api_key.encode())
    return encrypted.decode()


def decrypt_api_key(encrypted_key: str) -> str:
    """
    Decrypt an API key from storage.

    Args:
        encrypted_key: Encrypted API key string

    Returns:
        str: Decrypted plain text API key
    """
    if not encrypted_key:
        return ""

    fernet = Fernet(_get_encryption_key())
    decrypted = fernet.decrypt(encrypted_key.encode())
    return decrypted.decode()
