"""Kontrak dasar (abstract base class) untuk seluruh algoritma kriptografi."""

from abc import ABC, abstractmethod
from typing import Tuple


class BaseCipher(ABC):
    """Interface standar yang harus diimplementasikan oleh setiap algoritma kriptografi."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Nama algoritma untuk ditampilkan/diidentifikasi."""

    @abstractmethod
    def derive_key(self, password: str, salt: bytes) -> bytes:
        """Menurunkan kunci kriptografi berukuran tetap dari input password pengguna.

        Args:
            password: Kunci teks yang dimasukkan pengguna di GUI.
            salt: Byte acak untuk mencegah rainbow table / reuse key.

        Returns:
            Kunci biner dengan panjang sesuai kebutuhan algoritma.
        """

    @abstractmethod
    def encrypt_bytes(self, plaintext: bytes, password: str) -> Tuple[bytes, bytes, bytes]:
        """Mengenkripsi payload byte video.

        Args:
            plaintext: Data biner video asli.
            password: Kunci dari pengguna.

        Returns:
            Tuple (salt, iv_or_nonce, ciphertext_dengan_tag).
        """

    @abstractmethod
    def decrypt_bytes(
        self,
        ciphertext: bytes,
        password: str,
        salt: bytes,
        iv_or_nonce: bytes,
    ) -> bytes:
        """Mendekripsi payload byte kembali ke byte video asli.

        Args:
            ciphertext: Data terenkripsi (termasuk tag autentikasi jika ada).
            password: Kunci dari pengguna.
            salt: Salt yang disimpan di header file terenkripsi.
            iv_or_nonce: IV atau Nonce yang disimpan di header file terenkripsi.

        Returns:
            Data biner video asli (plaintext).
        """
