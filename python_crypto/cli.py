"""Command-Line Interface (CLI) sebagai penghubung antara GUI Java Swing dan Python Crypto Engine."""

import argparse
import sys
from pathlib import Path
from typing import Dict, Type

from crypto_engine import (
    AESCCMCipher,
    AESCipher,
    BaseCipher,
    CamelliaCipher,
    ChaCha20Cipher,
    VideoDecryptor,
    VideoEncryptor,
)

ALGORITHM_REGISTRY: Dict[str, Type[BaseCipher]] = {
    "AES": AESCipher,
    "AES-CCM": AESCCMCipher,
    "CHACHA20": ChaCha20Cipher,
    "CAMELLIA": CamelliaCipher,
}


def get_cipher(algorithm_name: str) -> BaseCipher:
    """Mengambil instance class algoritma kriptografi berdasarkan nama pilihan."""
    key = algorithm_name.strip().upper()
    cipher_cls = ALGORITHM_REGISTRY.get(key)
    if cipher_cls is None:
        supported = ", ".join(ALGORITHM_REGISTRY.keys())
        raise ValueError(f"Algoritma '{algorithm_name}' tidak dikenal. Pilihan: {supported}")
    return cipher_cls()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="CLI Kriptografi File Video (dipanggil oleh Java Swing atau langsung via terminal)."
    )
    parser.add_argument(
        "--mode",
        required=True,
        choices=["encrypt", "decrypt"],
        help="Mode operasi: encrypt atau decrypt",
    )
    parser.add_argument(
        "--algorithm",
        required=True,
        help="Nama algoritma kriptografi (contoh: AES, ChaCha20)",
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path file input (video untuk encrypt, .enc untuk decrypt)",
    )
    parser.add_argument(
        "--key",
        required=True,
        help="Kunci enkripsi/dekripsi",
    )
    parser.add_argument(
        "--output",
        required=False,
        default=None,
        help="Path file output (opsional)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output) if args.output else None

    try:
        cipher = get_cipher(args.algorithm)
        if args.mode == "encrypt":
            encryptor = VideoEncryptor(cipher)
            result_path = encryptor.encrypt_file(input_path, args.key, output_path)
            print(f"SUCCESS|Enkripsi selesai: {result_path}")
        else:
            decryptor = VideoDecryptor(cipher)
            result_path = decryptor.decrypt_file(input_path, args.key, output_path)
            print(f"SUCCESS|Dekripsi selesai: {result_path}")
        return 0
    except NotImplementedError as exc:
        print(f"TODO|{exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ERROR|{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
