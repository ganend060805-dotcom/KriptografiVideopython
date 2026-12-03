"""Class khusus untuk menangani alur proses dekripsi file video."""

from pathlib import Path
from typing import Optional

from .base_cipher import BaseCipher


class VideoDecryptor:
    """Mengelola pembacaan file terenkripsi (.enc), pemanggilan cipher, dan pemulihan video."""

    MAGIC_HEADER = b"KVID"

    def __init__(self, cipher: BaseCipher) -> None:
        self.cipher = cipher

    def validate_encrypted_file(self, input_path: Path) -> None:
        """Memastikan file terenkripsi ada dan valid."""
        if not input_path.is_file():
            raise FileNotFoundError(f"File terenkripsi tidak ditemukan: {input_path}")

    def build_output_path(
        self,
        input_path: Path,
        original_ext: str,
        output_path: Optional[Path] = None,
    ) -> Path:
        """Menentukan nama file video hasil dekripsi agar dapat diputar kembali."""
        if output_path is not None:
            return output_path

        base_name = input_path.name
        if base_name.lower().endswith(".enc"):
            base_name = base_name[:-4]
        stem = Path(base_name).stem
        ext = original_ext if original_ext.startswith(".") else f".{original_ext}"
        return input_path.with_name(f"{stem}_decrypted{ext}")

    def decrypt_file(
        self,
        input_path: Path,
        password: str,
        output_path: Optional[Path] = None,
    ) -> Path:
        """Menjalankan proses dekripsi file terenkripsi menjadi file video yang dapat diputar.

        Args:
            input_path: Lokasi file terenkripsi (.enc).
            password: Kunci dekripsi dari pengguna.
            output_path: Lokasi output opsional.

        Returns:
            Path file video hasil dekripsi.
        """
        self.validate_encrypted_file(input_path)
        if not password:
            raise ValueError("Kunci dekripsi tidak boleh kosong.")

        data = input_path.read_bytes()
        offset = len(self.MAGIC_HEADER)
        if len(data) < offset + 3 or data[:offset] != self.MAGIC_HEADER:
            raise ValueError("Format file tidak valid: header KVID tidak ditemukan.")

        def read_field() -> bytes:
            nonlocal offset
            if offset >= len(data):
                raise ValueError("Format file terenkripsi rusak atau tidak lengkap.")
            length = data[offset]
            offset += 1
            if length == 0 or offset + length > len(data):
                raise ValueError("Format file terenkripsi rusak atau tidak lengkap.")
            value = data[offset:offset + length]
            offset += length
            return value

        try:
            original_ext = read_field().decode("ascii")
        except UnicodeDecodeError as exc:
            raise ValueError("Ekstensi pada file terenkripsi tidak valid.") from exc
        if not original_ext.startswith(".") or len(original_ext) > 16:
            raise ValueError("Ekstensi pada file terenkripsi tidak valid.")
        salt = read_field()
        nonce = read_field()
        ciphertext = data[offset:]
        if not ciphertext:
            raise ValueError("Payload file terenkripsi kosong.")

        plaintext = self.cipher.decrypt_bytes(ciphertext, password, salt, nonce)
        target_path = self.build_output_path(input_path, original_ext, output_path)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_bytes(plaintext)
        return target_path
