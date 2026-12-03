"""Streamlit interface for encrypting and decrypting video files."""

import logging
import tempfile
from pathlib import Path

import streamlit as st

from python_crypto.crypto_engine import (
    AESCCMCipher,
    AESCipher,
    CamelliaCipher,
    ChaCha20Cipher,
    VideoDecryptor,
    VideoEncryptor,
)

LOGGER = logging.getLogger(__name__)
MAX_UPLOAD_BYTES = 100 * 1024 * 1024
ALGORITHMS = {
    "AES-256-GCM": AESCipher,
    "ChaCha20-Poly1305": ChaCha20Cipher,
    "AES-256-CCM": AESCCMCipher,
    "Camellia-256-CBC + HMAC": CamelliaCipher,
}
VIDEO_EXTENSIONS = ["mp4", "avi", "mkv", "mov", "wmv", "flv", "webm"]


def _clear_result() -> None:
    st.session_state.pop("result", None)


def _uploaded_filename(filename: str) -> str:
    return filename.replace("\\", "/").rsplit("/", 1)[-1]


st.set_page_config(page_title="KriptoVideo", page_icon="🔐")
st.title("KriptoVideo")
st.caption("Enkripsi dan dekripsi file video dengan algoritma kriptografi.")

operation = st.radio(
    "Pilih proses",
    ["Enkripsi", "Dekripsi"],
    horizontal=True,
    key="operation",
    on_change=_clear_result,
)
is_encrypt = operation == "Enkripsi"

uploaded_file = st.file_uploader(
    "Pilih file video" if is_encrypt else "Pilih file terenkripsi (.enc)",
    type=VIDEO_EXTENSIONS if is_encrypt else ["enc"],
    key="encrypt_upload" if is_encrypt else "decrypt_upload",
    on_change=_clear_result,
)
algorithm_name = st.selectbox(
    "Algoritma",
    list(ALGORITHMS),
    key="algorithm",
    on_change=_clear_result,
)
password = st.text_input(
    "Kunci rahasia",
    type="password",
    key="password",
    autocomplete="new-password",
    on_change=_clear_result,
)

if st.button(operation, type="primary"):
    st.session_state.pop("result", None)
    if uploaded_file is None:
        st.error("Pilih file terlebih dahulu.")
    elif uploaded_file.size > MAX_UPLOAD_BYTES:
        st.error("Ukuran file melebihi batas 100 MB.")
    elif not password:
        st.error("Kunci rahasia tidak boleh kosong.")
    else:
        filename = _uploaded_filename(uploaded_file.name)
        if not filename:
            st.error("Nama file tidak valid.")
        else:
            try:
                with st.spinner("Sedang memproses file..."):
                    with tempfile.TemporaryDirectory(prefix="kriptovideo-") as temp_dir:
                        input_path = Path(temp_dir) / filename
                        input_path.write_bytes(uploaded_file.getvalue())
                        cipher = ALGORITHMS[algorithm_name]()
                        if is_encrypt:
                            output_path = VideoEncryptor(cipher).encrypt_file(
                                input_path, password
                            )
                        else:
                            output_path = VideoDecryptor(cipher).decrypt_file(
                                input_path, password
                            )
                        st.session_state["result"] = {
                            "data": output_path.read_bytes(),
                            "filename": output_path.name,
                        }
                st.success("Proses selesai. Unduh file hasil di bawah.")
            except (FileNotFoundError, ValueError) as exc:
                st.error(str(exc))
            except Exception:
                LOGGER.exception("Proses Streamlit gagal")
                st.error("Proses gagal karena kesalahan internal.")

result = st.session_state.get("result")
if result:
    st.download_button(
        "Unduh " + result["filename"],
        data=result["data"],
        file_name=result["filename"],
        mime="application/octet-stream",
    )

st.caption("Batas unggah 100 MB. Untuk dekripsi, gunakan algoritma dan kunci yang sama.")
