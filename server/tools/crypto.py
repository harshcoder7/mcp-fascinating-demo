"""Encryption and decryption tools for MCP demo."""
import base64
from typing import Dict


def encrypt_message(message: str, method: str = "caesar", key: int = 3) -> Dict:
    """
    Encrypt a message using various methods.

    Args:
        message: The text to encrypt
        method: Encryption method ("caesar", "rot13", "base64", "xor")
        key: Encryption key (used for caesar and xor methods)

    Returns:
        Dictionary with encrypted message and metadata
    """
    method = method.lower()

    if method == "caesar":
        encrypted = _caesar_cipher(message, key)
        description = f"Caesar cipher with shift of {key}"
    elif method == "rot13":
        encrypted = _rot13(message)
        description = "ROT13 substitution cipher"
        key = 13
    elif method == "base64":
        encrypted = base64.b64encode(message.encode()).decode()
        description = "Base64 encoding"
    elif method == "xor":
        encrypted = _xor_cipher(message, key)
        description = f"XOR cipher with key {key}"
    else:
        return {
            "success": False,
            "error": f"Unknown method: {method}",
            "supported_methods": ["caesar", "rot13", "base64", "xor"]
        }

    return {
        "success": True,
        "original_message": message,
        "encrypted_message": encrypted,
        "method": method,
        "key": key,
        "description": description,
        "original_length": len(message),
        "encrypted_length": len(encrypted),
        "original_bytes": message.encode().hex(),
        "encrypted_bytes": encrypted.encode().hex() if isinstance(encrypted, str) else encrypted.hex(),
    }


def decrypt_message(encrypted: str, method: str = "caesar", key: int = 3) -> Dict:
    """
    Decrypt a message using various methods.

    Args:
        encrypted: The text to decrypt
        method: Decryption method ("caesar", "rot13", "base64", "xor")
        key: Decryption key (used for caesar and xor methods)

    Returns:
        Dictionary with decrypted message and metadata
    """
    method = method.lower()

    try:
        if method == "caesar":
            decrypted = _caesar_cipher(encrypted, -key)
            description = f"Caesar cipher with reverse shift of {key}"
        elif method == "rot13":
            decrypted = _rot13(encrypted)
            description = "ROT13 substitution cipher (self-inverse)"
            key = 13
        elif method == "base64":
            decrypted = base64.b64decode(encrypted.encode()).decode()
            description = "Base64 decoding"
        elif method == "xor":
            decrypted = _xor_cipher(encrypted, key)
            description = f"XOR cipher with key {key} (self-inverse)"
        else:
            return {
                "success": False,
                "error": f"Unknown method: {method}",
                "supported_methods": ["caesar", "rot13", "base64", "xor"]
            }

        return {
            "success": True,
            "encrypted_message": encrypted,
            "decrypted_message": decrypted,
            "method": method,
            "key": key,
            "description": description,
            "encrypted_length": len(encrypted),
            "decrypted_length": len(decrypted),
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Decryption failed: {str(e)}",
            "encrypted_message": encrypted,
            "method": method,
        }


def _caesar_cipher(text: str, shift: int) -> str:
    """Apply Caesar cipher with given shift."""
    result = []
    for char in text:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            shifted = (ord(char) - base + shift) % 26
            result.append(chr(base + shifted))
        else:
            result.append(char)
    return ''.join(result)


def _rot13(text: str) -> str:
    """Apply ROT13 cipher (Caesar with shift 13)."""
    return _caesar_cipher(text, 13)


def _xor_cipher(text: str, key: int) -> str:
    """Apply XOR cipher with single-byte key."""
    return ''.join(chr(ord(char) ^ (key % 256)) for char in text)
