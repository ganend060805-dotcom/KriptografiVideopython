"""Camellia-256-CBC dengan HMAC-SHA256 untuk payload biner terautentikasi."""

import os
from typing import Tuple

from cryptography.hazmat.primitives import hashes, hmac, padding
from cryptography.hazmat.primitives.ciphers import Cipher, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

try:
    # Lokasi Camellia pada cryptography versi baru.
    from cryptography.hazmat.decrepit.ciphers.algorithms import Camellia
except ImportError:  # pragma: no cover - kompatibilitas cryptography versi lama
    from cryptography.hazmat.primitives.ciphers.algorithms import Camellia

from .base_cipher import BaseCipher


class CamelliaCipher(BaseCipher):
    """Camellia-256-CBC dengan encrypt-then-MAC HMAC-SHA256."""

    KEY_SIZE = 64  # 32 byte Camellia + 32 byte kunci HMAC
    SALT_SIZE = 16
    NONCE_SIZE = 16
    TAG_SIZE = 32
    KDF_ITERATIONS = 600_000

    @property
    def name(self) -> str:
        return "Camellia-256-CBC-HMAC"

    def derive_key(self, password: str, salt: bytes) -> bytes:
        if not password:
            raise ValueError("Kunci enkripsi tidak boleh kosong.")
        if len(salt) != self.SALT_SIZE:
            raise ValueError("Panjang salt Camellia tidak valid.")
        return PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.KEY_SIZE,
            salt=salt,
            iterations=self.KDF_ITERATIONS,
        ).derive(password.encode("utf-8"))

    def encrypt_bytes(self, plaintext: bytes, password: str) -> Tuple[bytes, bytes, bytes]:
        salt = os.urandom(self.SALT_SIZE)
        nonce = os.urandom(self.NONCE_SIZE)
        keys = self.derive_key(password, salt)
        padder = padding.PKCS7(128).padder()
        padded = padder.update(plaintext) + padder.finalize()
        encryptor = Cipher(Camellia(keys[:32]), modes.CBC(nonce)).encryptor()
        ciphertext = encryptor.update(padded) + encryptor.finalize()
        authenticator = hmac.HMAC(keys[32:], hashes.SHA256())
        authenticator.update(nonce + ciphertext)
        return salt, nonce, ciphertext + authenticator.finalize()

    def decrypt_bytes(
        self, ciphertext: bytes, password: str, salt: bytes, iv_or_nonce: bytes
    ) -> bytes:
        if len(iv_or_nonce) != self.NONCE_SIZE:
            raise ValueError("Panjang nonce Camellia tidak valid.")
        if len(ciphertext) < self.TAG_SIZE:
            raise ValueError("Payload Camellia tidak valid.")
        encrypted, tag = ciphertext[:-self.TAG_SIZE], ciphertext[-self.TAG_SIZE:]
        try:
            keys = self.derive_key(password, salt)
            authenticator = hmac.HMAC(keys[32:], hashes.SHA256())
            authenticator.update(iv_or_nonce + encrypted)
            authenticator.verify(tag)
            decryptor = Cipher(Camellia(keys[:32]), modes.CBC(iv_or_nonce)).decryptor()
            padded = decryptor.update(encrypted) + decryptor.finalize()
            unpadder = padding.PKCS7(128).unpadder()
            return unpadder.update(padded) + unpadder.finalize()
        except Exception as exc:
            raise ValueError("Kunci salah atau isi file terenkripsi rusak.") from exc
