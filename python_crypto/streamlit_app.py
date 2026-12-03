"""Streamlit interface for encrypting and decrypting video files."""

import logging
import tempfile
from pathlib import Path

import streamlit as st

from crypto_engine import (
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


def _process_file(uploaded_file, algorithm_name: str, password: str, is_encrypt: bool) -> None:
    st.session_state.pop("result", None)
    if uploaded_file is None:
        st.error("Pilih file terlebih dahulu.")
        return
    if uploaded_file.size > MAX_UPLOAD_BYTES:
        st.error("Ukuran file melebihi batas 100 MB.")
        return
    if not password:
        st.error("Kunci rahasia tidak boleh kosong.")
        return

    filename = _uploaded_filename(uploaded_file.name)
    if not filename or filename in {".", ".."}:
        st.error("Nama file tidak valid.")
        return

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
        st.success("Selesai. File hasil siap diunduh.")
    except (FileNotFoundError, ValueError) as exc:
        st.error(str(exc))
    except Exception:
        LOGGER.exception("Proses Streamlit gagal")
        st.error("Proses gagal karena kesalahan internal.")


st.set_page_config(page_title="KriptoVideo", page_icon="🔐", layout="wide")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    :root { color-scheme:light; }
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
      background: #dedede !important;
      color: #111 !important;
      --background-color:#dedede;
      --secondary-background-color:#fff;
      --text-color:#111;
      --primary-color:#1877ef;
      font-family: "DM Sans", Arial, sans-serif;
    }
    [data-testid="stHeader"], [data-testid="stToolbar"] {
      height: 0;
      visibility: hidden;
    }
    [data-testid="stAppViewContainer"] .main .block-container {
      max-width: 1152px;
      margin: 0 auto;
      padding: 0 10px 36px;
      overflow: hidden;
      border-radius: 7px;
      background-color: #fbfbfb !important;
      background-image: radial-gradient(#ececec .75px, transparent .75px) !important;
      background-size: 6px 6px;
      box-shadow: 0 30px 30px #0001;
    }
    .kv-nav {
      height: 55px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 30px;
      background: #fff;
    }
    .kv-brand { display:flex; align-items:center; gap:10px; font-size:21px; font-weight:700; letter-spacing:-1px; }
    .kv-mark { display:grid; grid-template-columns:repeat(2,6px); gap:3px; width:18px; }
    .kv-mark i { width:6px; height:6px; border-radius:50%; background:#111; }
    .kv-mark i:first-child { background:#19c7e9; }
    .kv-nav-links, .kv-account { display:flex; align-items:center; gap:25px; }
    .kv-nav a { color:#111; text-decoration:none; font-size:12px; }
    .kv-account .kv-outline { border:1px solid #dbe0e8; border-radius:10px; padding:9px 17px; }
    .kv-hero {
      position:relative; min-height:647px; overflow:hidden; border:1px solid #e5e5e5;
      border-radius:25px; background-color:#fdfdfd;
      background-image:radial-gradient(#e5e5e5 .8px,transparent .8px); background-size:6px 6px;
    }
    .kv-hero:after {
      content:""; position:absolute; inset:0; pointer-events:none;
      background:linear-gradient(90deg,#fff8 0%,transparent 23%,transparent 77%,#fff8 100%);
    }
    .kv-center { position:relative; z-index:3; display:flex; flex-direction:column; align-items:center; text-align:center; padding-top:190px; }
    .kv-eyebrow { margin-bottom:12px; color:#1773ed; font-size:11px; font-weight:700; letter-spacing:.15em; text-transform:uppercase; }
    .kv-center h1 { margin:0; color:#111; font-size:clamp(42px,6.3vw,65px); line-height:1.03; font-weight:500; letter-spacing:-3px; }
    .kv-center h1 span { color:#a7a7a7; }
    .kv-center p { margin:25px 0; color:#212121; font-size:14px; }
    .kv-primary { border-radius:9px; background:#1877ef; color:#fff!important; padding:14px 28px; font-size:14px!important; font-weight:600; box-shadow:0 7px 12px #1977ee32; }
    .kv-float { position:absolute; z-index:2; border:1px solid #ddd; border-radius:15px; background:#f7f7f7; box-shadow:0 12px 15px #0002; }
    .kv-sticky { left:26px; top:50px; width:166px; height:170px; padding:16px 13px; background:#fff27c; transform:rotate(5deg); font:16px/1.1 cursive; }
    .kv-pin { position:absolute; top:-7px; left:76px; width:10px; height:10px; border-radius:50%; background:#ed4459; }
    .kv-check { left:51px; top:188px; width:76px; height:76px; display:grid; place-items:center; transform:rotate(-2deg); }
    .kv-check b { display:grid; place-items:center; width:35px; height:35px; border-radius:7px; background:linear-gradient(#4ba0ff,#176ee3); color:#fff; font-size:28px; }
    .kv-reminder { right:28px; top:42px; width:145px; height:173px; padding:23px 14px; transform:rotate(10deg); }
    .kv-reminder h3 { margin:0 0 25px; font-size:14px; }
    .kv-reminder p { margin:3px 0; color:#555; font-size:10px; }
    .kv-reminder .kv-time { display:block; margin-top:13px; border-radius:6px; background:#def8fc; color:#0b9ab9; padding:7px; font-size:9px; }
    .kv-clock { right:142px; top:82px; width:72px; height:72px; display:grid; place-items:center; font-size:29px; transform:rotate(-6deg); }
    .kv-tasks { left:38px; bottom:-32px; width:239px; padding:19px; transform:rotate(2deg); }
    .kv-tasks h3, .kv-integrations h3 { margin:0 0 13px; font-size:14px; }
    .kv-task { display:flex; align-items:center; gap:8px; margin:11px 0; font-size:9px; }
    .kv-bar { height:4px; flex:1; overflow:hidden; border-radius:9px; background:#ddd; }
    .kv-bar i { display:block; width:62%; height:100%; background:#22b7d6; }
    .kv-integrations { right:40px; bottom:-30px; width:235px; padding:25px 18px; transform:rotate(8deg); }
    .kv-apps { display:flex; gap:8px; }
    .kv-app { width:54px; height:54px; display:grid; place-items:center; border-radius:14px; background:#fff; font-size:27px; box-shadow:0 5px 10px #0001; }
    .kv-workspace {
      position:relative; overflow:hidden; margin-top:0; padding:72px 60px 55px; border-top:1px solid #ededed;
      background:#fbfbfb; background-image:radial-gradient(#ececec .75px,transparent .75px); background-size:6px 6px;
    }
    .kv-workspace:before { content:""; position:absolute; inset:0; pointer-events:none; background:radial-gradient(ellipse at 50% 0%,#fff 5%,#ffffffb8 48%,#fbfbfb 84%); }
    .kv-workspace-title { position:relative; text-align:center; margin-bottom:30px; }
    .kv-pill { display:inline-block; padding:8px 17px; border:1px solid #dedede; border-radius:999px; background:#fff; box-shadow:0 8px 14px #00000013; color:#666; font-size:12px; }
    .kv-workspace-title h2 { margin:20px 0 9px; color:#111; font-size:clamp(30px,4vw,47px); line-height:1; letter-spacing:-2.5px; font-weight:500; }
    .kv-workspace-title p { margin:0; color:#777; font-size:14px; }
    .st-key-form_card {
      position:relative; width:100%; max-width:850px!important; margin:0 auto!important; overflow:hidden;
      box-sizing:border-box; padding:5px 27px 0!important; border:1px solid #e4e4e4!important;
      border-radius:19px; background:#fff!important; box-shadow:0 17px 34px #0000000b;
    }
    .st-key-form_card:before {
      content:""; position:absolute; top:0; left:0; right:0; height:5px;
      background:linear-gradient(90deg,#1f79f1,#33c9ee);
    }
    .kv-form-top { display:flex; align-items:center; justify-content:space-between; padding:18px 0 16px; border-bottom:1px solid #ececec; margin-bottom:8px; }
    .kv-form-top h3 { margin:0; color:#111; font-size:18px; font-weight:600; }
    .kv-safe { border-radius:99px; padding:6px 10px; background:#effbf7; color:#078b57; font-size:11px; }
    [data-testid="stFileUploader"] label, [data-testid="stSelectbox"] label, [data-testid="stTextInput"] label { color:#222!important; font-size:12px!important; font-weight:700!important; }
    [data-testid="stFileUploader"] { color:#555!important; }
    [data-testid="stFileUploader"] section { border:1px solid #dbe0e8!important; border-radius:8px!important; background:#fff!important; }
    [data-testid="stFileUploader"] section * { color:#555!important; }
    [data-testid="stFileUploader"] button { border:0!important; border-radius:6px!important; background:#edf4ff!important; color:#176ee3!important; }
    [data-testid="stSelectbox"] [data-baseweb="select"],
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stTextInput"] input { border:1px solid #dbe0e8!important; border-radius:8px!important; background:#fff!important; color:#111!important; }
    [data-testid="stSelectbox"] [data-baseweb="select"] * { color:#111!important; }
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button {
      min-height:42px; border:0; border-radius:8px; background:#176ee3; color:#fff; font-weight:700;
    }
    [data-testid="stHorizontalBlock"] > div:nth-child(2) [data-testid="stButton"] button { background:#14a873; }
    [data-testid="stAlert"] { max-width:850px; margin:10px auto; }
    .kv-note {
      margin:12px -27px 0; padding:15px 27px; border-top:1px solid #ececec;
      background:#fff; color:#666; font-size:11px; line-height:1.5;
    }
    .kv-trust { display:flex; justify-content:center; flex-wrap:wrap; gap:24px; margin:20px auto 0; color:#6c6c6c; font-size:11px; }
    .kv-footer { padding:0 0 22px; background:transparent; color:#777; text-align:center; font-size:11px; }
    @media(max-width:760px) {
      [data-testid="stAppViewContainer"] .main .block-container { padding:0 0 25px; }
      .kv-nav { padding:0 18px; }
      .kv-nav-links { display:none; }
      .kv-account a:first-child { display:none; }
      .kv-hero { min-height:590px; border-radius:0; }
      .kv-center { padding:175px 22px 0; }
      .kv-center h1 { font-size:44px; letter-spacing:-2px; }
      .kv-float { transform:scale(.72); }
      .kv-sticky { left:-14px; top:26px; }
      .kv-check { left:9px; top:154px; }
      .kv-reminder { right:-21px; top:25px; }
      .kv-clock { right:73px; top:73px; }
      .kv-tasks { left:-37px; bottom:-38px; }
      .kv-integrations { right:-48px; bottom:-43px; }
      .kv-workspace { padding:55px 18px; }
      .st-key-form_card { padding:5px 19px 0!important; }
      .kv-note { margin:12px -19px 0; padding:15px 19px; }
      .kv-form-top { align-items:flex-start; flex-direction:column; gap:9px; }
      .kv-trust { gap:12px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <header class="kv-nav">
      <div class="kv-brand"><span class="kv-mark"><i></i><i></i><i></i><i></i></span>KriptoVideo</div>
      <nav class="kv-nav-links">
        <a href="#panduan">Features</a><a href="#aplikasi">Solutions</a>
        <a href="#panduan">Resources</a><a href="#aplikasi">Pricing</a>
      </nav>
      <div class="kv-account"><a href="#panduan">Panduan</a><a class="kv-outline" href="#aplikasi">Mulai proses</a></div>
    </header>
    <section class="kv-hero" id="panduan">
      <div class="kv-float kv-sticky"><span class="kv-pin"></span>Simpan kunci untuk membuka file kembali dengan aman.</div>
      <div class="kv-float kv-check"><b>✓</b></div><div class="kv-float kv-clock">⏱</div>
      <article class="kv-float kv-reminder"><h3>Pengingat</h3><p><b>Simpan kunci</b></p><p>Jangan bagikan ke orang lain.</p><span class="kv-time">Enkripsi aman</span></article>
      <article class="kv-float kv-tasks"><h3>Proses aman</h3><div class="kv-task">1. Pilih video <span class="kv-bar"><i></i></span></div><div class="kv-task">2. Buat kunci <span class="kv-bar"><i style="width:82%"></i></span></div></article>
      <article class="kv-float kv-integrations"><h3>Algoritma modern</h3><div class="kv-apps"><span class="kv-app">🔒</span><span class="kv-app">⚡</span><span class="kv-app">✓</span></div></article>
      <div class="kv-center"><span class="kv-eyebrow">Kriptografi video</span><h1>Enkripsi, simpan, dan<br><span>lindungi video Anda</span></h1><p>Lindungi file penting dengan algoritma enkripsi modern.</p><a class="kv-primary" href="#aplikasi">Mulai enkripsi</a></div>
    </section>
    <section class="kv-workspace" id="aplikasi">
      <div class="kv-workspace-title"><span class="kv-pill">Solusi enkripsi</span><h2>Proses file video Anda</h2><p>Pilih video, tentukan algoritma, lalu unduh hasilnya.</p></div>
    </section>
    """,
    unsafe_allow_html=True,
)

with st.container(key="form_card"):
    st.markdown(
        '<div class="kv-form-top"><h3>Enkripsi &amp; dekripsi</h3><span class="kv-safe">● Proses aman</span></div>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "File video atau file terenkripsi",
        type=VIDEO_EXTENSIONS + ["enc"],
        key="video_upload",
        on_change=_clear_result,
    )
    algorithm_column, password_column = st.columns(2)
    with algorithm_column:
        algorithm_name = st.selectbox(
            "Algoritma",
            list(ALGORITHMS),
            key="algorithm",
            on_change=_clear_result,
        )
    with password_column:
        password = st.text_input(
            "Kunci rahasia",
            type="password",
            key="password",
            autocomplete="new-password",
            on_change=_clear_result,
        )
    encrypt_column, decrypt_column = st.columns(2)
    with encrypt_column:
        encrypt_clicked = st.button("Enkripsi file", type="primary", key="encrypt_button")
    with decrypt_column:
        decrypt_clicked = st.button("Dekripsi file", type="primary", key="decrypt_button")

    if encrypt_clicked:
        _process_file(uploaded_file, algorithm_name, password, True)
    elif decrypt_clicked:
        _process_file(uploaded_file, algorithm_name, password, False)

    result = st.session_state.get("result")
    if result:
        st.download_button(
            "Unduh " + result["filename"],
            data=result["data"],
            file_name=result["filename"],
            mime="application/octet-stream",
        )
    st.markdown(
        '<div class="kv-note"><b>Catatan:</b> batas unggah 100 MB. Saat dekripsi, gunakan algoritma dan kunci yang sama persis.</div>',
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="kv-trust"><span>AES-256-GCM</span><span>ChaCha20-Poly1305</span><span>AES-256-CCM</span><span>Camellia-256-CBC + HMAC</span></div>
    <footer class="kv-footer">KriptoVideo — Enkripsi file video berbasis web.</footer>
    """,
    unsafe_allow_html=True,
)
