"""Class khusus untuk menangani alur proses enkripsi file video."""

from pathlib import Path
from typing import Optional

from .base_cipher import BaseCipher


class VideoEncryptor:
    """Mengelola pembacaan file video, pemanggilan cipher, dan penyimpanan file terenkripsi."""

    MAGIC_HEADER = b"KVID"
    SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm"}

    def __init__(self, cipher: BaseCipher) -> None:
        self.cipher = cipher

    def validate_input_file(self, input_path: Path) -> None:
        """Memastikan file video ada dan memiliki ekstensi video yang didukung."""
        if not input_path.is_file():
            raise FileNotFoundError(f"File video tidak ditemukan: {input_path}")

        if input_path.suffix.lower() not in self.SUPPORTED_VIDEO_EXTENSIONS:
            raise ValueError(
                f"Ekstensi file '{input_path.suffix}' tidak termasuk format video yang didukung."
            )

    def build_output_path(self, input_path: Path, output_path: Optional[Path] = None) -> Path:
        """Menentukan path output file terenkripsi (default: <nama_file>.<ext>.enc)."""
        if output_path is not None:
            return output_path
        return input_path.with_name(f"{input_path.name}.enc")

    def encrypt_file(
        self,
        input_path: Path,
        password: str,
        output_path: Optional[Path] = None,
    ) -> Path:
        """Menjalankan proses enkripsi file video.

        Args:
            input_path: Lokasi file video asli (mis. video.mp4).
            password: Kunci enkripsi dari pengguna.
            output_path: Lokasi output opsional.

        Returns:
            Path file hasil enkripsi.
        """
        self.validate_input_file(input_path)
        if not password:
            raise ValueError("Kunci enkripsi tidak boleh kosong.")

        target_path = self.build_output_path(input_path, output_path)

        video_bytes = input_path.read_bytes()
        salt, nonce, ciphertext = self.cipher.encrypt_bytes(video_bytes, password)
        extension = input_path.suffix.lower().encode("ascii")
        if len(extension) > 255:
            raise ValueError("Ekstensi file terlalu panjang.")

        # Header: KVID | ext-len | ext | salt-len | salt | nonce-len | nonce | ciphertext.
        payload = (
            self.MAGIC_HEADER
            + bytes([len(extension)]) + extension
            + bytes([len(salt)]) + salt
            + bytes([len(nonce)]) + nonce
            + ciphertext
        )
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_bytes(payload)
        return target_path
