"""AES-256-CCM untuk enkripsi payload biner terautentikasi."""

import os
from typing import Tuple

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESCCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .base_cipher import BaseCipher


class AESCCMCipher(BaseCipher):
    """AES-CCM dengan tag autentikasi 128-bit."""

    KEY_SIZE = 32
    SALT_SIZE = 16
    NONCE_SIZE = 13
    KDF_ITERATIONS = 600_000

    @property
    def name(self) -> str:
        return "AES-CCM"

    def derive_key(self, password: str, salt: bytes) -> bytes:
        if not password:
            raise ValueError("Kunci enkripsi tidak boleh kosong.")
        if len(salt) != self.SALT_SIZE:
            raise ValueError("Panjang salt AES-CCM tidak valid.")
        return PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.KEY_SIZE,
            salt=salt,
            iterations=self.KDF_ITERATIONS,
        ).derive(password.encode("utf-8"))

    def encrypt_bytes(self, plaintext: bytes, password: str) -> Tuple[bytes, bytes, bytes]:
        salt = os.urandom(self.SALT_SIZE)
        nonce = os.urandom(self.NONCE_SIZE)
        ciphertext = AESCCM(self.derive_key(password, salt), tag_length=16).encrypt(
            nonce, plaintext, None
        )
        return salt, nonce, ciphertext

    def decrypt_bytes(
        self, ciphertext: bytes, password: str, salt: bytes, iv_or_nonce: bytes
    ) -> bytes:
        if len(iv_or_nonce) != self.NONCE_SIZE:
            raise ValueError("Panjang nonce AES-CCM tidak valid.")
        try:
            return AESCCM(self.derive_key(password, salt), tag_length=16).decrypt(
                iv_or_nonce, ciphertext, None
            )
        except Exception as exc:
            raise ValueError("Kunci salah atau isi file terenkripsi rusak.") from exc
