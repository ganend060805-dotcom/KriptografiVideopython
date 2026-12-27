"""Enkripsi berantai Vigenere byte-wise lalu AES-256-GCM."""

import os
import re
from typing import Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .base_cipher import BaseCipher


class VigenereAESCipher(BaseCipher):
    """Vigenere untuk byte video, dilindungi lagi dengan AES-256-GCM."""

    KEY_SIZE = 32
    SALT_SIZE = 16
    NONCE_SIZE = 12

    def __init__(self, vigenere_key: str) -> None:
        if not vigenere_key:
            raise ValueError("Kunci teks Vigenere tidak boleh kosong.")
        self.vigenere_key = vigenere_key.encode("utf-8")
        if not self.vigenere_key:
            raise ValueError("Kunci teks Vigenere tidak valid.")

    @property
    def name(self) -> str:
        return "Vigenere + AES-256-GCM"

    @staticmethod
    def _aes_key(key_hex: str) -> bytes:
        if not re.fullmatch(r"[0-9a-fA-F]{64}", key_hex or ""):
            raise ValueError("Kunci AES harus tepat 64 karakter heksadesimal.")
        return bytes.fromhex(key_hex)

    def derive_key(self, password: str, salt: bytes) -> bytes:
        """Validasi dan konversi kunci AES heksadesimal menjadi 32 byte."""
        return self._aes_key(password)

    def _vigenere(self, data: bytes, decrypt: bool = False) -> bytes:
        shifts = self.vigenere_key
        direction = -1 if decrypt else 1
        return bytes((value + direction * shifts[i % len(shifts)]) % 256 for i, value in enumerate(data))

    def encrypt_bytes(self, plaintext: bytes, password: str) -> Tuple[bytes, bytes, bytes]:
        salt = os.urandom(self.SALT_SIZE)
        nonce = os.urandom(self.NONCE_SIZE)
        intermediate = self._vigenere(plaintext)
        ciphertext = AESGCM(self._aes_key(password)).encrypt(nonce, intermediate, None)
        return salt, nonce, ciphertext

    def decrypt_bytes(self, ciphertext: bytes, password: str, salt: bytes, iv_or_nonce: bytes) -> bytes:
        if len(iv_or_nonce) != self.NONCE_SIZE:
            raise ValueError("Panjang nonce AES tidak valid.")
        try:
            intermediate = AESGCM(self._aes_key(password)).decrypt(iv_or_nonce, ciphertext, None)
        except Exception as exc:
            raise ValueError("Kunci AES salah atau isi file terenkripsi rusak.") from exc
        return self._vigenere(intermediate, decrypt=True)
