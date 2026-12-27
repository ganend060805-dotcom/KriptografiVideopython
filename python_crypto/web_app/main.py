"""HTTP API dan halaman web untuk KriptoVideo."""

import os
import shutil
import tempfile
import logging
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.background import BackgroundTask

from crypto_engine import (
    AESCCMCipher,
    AESCipher,
    CamelliaCipher,
    ChaCha20Cipher,
    VideoDecryptor,
    VideoEncryptor,
    VigenereAESCipher,
)

APP_DIR = Path(__file__).parent
LOGGER = logging.getLogger(__name__)
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(100 * 1024 * 1024)))
ALGORITHMS = {
    "AES": AESCipher,
    "AES-CCM": AESCCMCipher,
    "CHACHA20": ChaCha20Cipher,
    "CAMELLIA": CamelliaCipher,
}

app = FastAPI(title="KriptoVideo", version="1.0.0")


def _cipher(algorithm: str):
    cipher_class = ALGORITHMS.get(algorithm.upper())
    if cipher_class is None:
        raise ValueError("Algoritma tidak valid.")
    return cipher_class()


def _safe_filename(filename: str | None, fallback: str) -> str:
    return Path(filename or fallback).name or fallback


def _save_upload(upload: UploadFile, directory: Path, fallback: str) -> Path:
    """Simpan upload bertahap dan hentikan jika melewati batas ukuran."""
    target = directory / _safe_filename(upload.filename, fallback)
    total = 0
    with target.open("wb") as destination:
        while chunk := upload.file.read(1024 * 1024):
            total += len(chunk)
            if total > MAX_UPLOAD_BYTES:
                raise ValueError(
                    f"Ukuran file melebihi batas {MAX_UPLOAD_BYTES // (1024 * 1024)} MB."
                )
            destination.write(chunk)
    return target


def _download(path: Path, directory: Path) -> FileResponse:
    response = FileResponse(
        path,
        media_type="application/octet-stream",
        filename=path.name,
        background=BackgroundTask(shutil.rmtree, directory, ignore_errors=True),
    )
    # Header sederhana agar JavaScript dapat mempertahankan nama file asli,
    # termasuk ekstensi .enc, tanpa perlu mengurai Content-Disposition.
    response.headers["X-Download-Filename"] = path.name
    return response


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/encrypt")
def encrypt_video(
    file: UploadFile = File(...),
    vigenere_key: str = Form(...),
    aes_key: str = Form(...),
):
    directory = Path(tempfile.mkdtemp(prefix="kriptovideo-"))
    try:
        input_path = _save_upload(file, directory, "video")
        result = VideoEncryptor(VigenereAESCipher(vigenere_key)).encrypt_file(input_path, aes_key)
        return _download(result, directory)
    except (FileNotFoundError, ValueError) as exc:
        shutil.rmtree(directory, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        shutil.rmtree(directory, ignore_errors=True)
        LOGGER.exception("Enkripsi web gagal")
        raise HTTPException(status_code=500, detail="Proses enkripsi gagal.") from None
    finally:
        file.file.close()


@app.post("/api/decrypt")
def decrypt_video(
    file: UploadFile = File(...),
    vigenere_key: str = Form(...),
    aes_key: str = Form(...),
):
    directory = Path(tempfile.mkdtemp(prefix="kriptovideo-"))
    try:
        input_path = _save_upload(file, directory, "video.enc")
        result = VideoDecryptor(VigenereAESCipher(vigenere_key)).decrypt_file(input_path, aes_key)
        return _download(result, directory)
    except (FileNotFoundError, ValueError) as exc:
        shutil.rmtree(directory, ignore_errors=True)
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception:
        shutil.rmtree(directory, ignore_errors=True)
        LOGGER.exception("Dekripsi web gagal")
        raise HTTPException(status_code=500, detail="Proses dekripsi gagal.") from None
    finally:
        file.file.close()


app.mount("/", StaticFiles(directory=APP_DIR / "static", html=True), name="static")
