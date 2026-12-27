# KriptoVideo — Aplikasi Enkripsi & Dekripsi File Video

Project tugas kuliah Kriptografi File dengan pemisahan arsitektur:
- **GUI (Frontend):** Java Swing (`java_gui/`)
- **Engine Kriptografi (Backend):** Python 3 (`python_crypto/`)
- **Web App:** FastAPI + halaman browser (`python_crypto/web_app/`)

Dokumen spesifikasi lengkap tersedia pada [`PRD.md`](PRD.md).

---

## Struktur Project

```text
KriptografiVideopython/
├── PRD.md
├── README.md
├── python_crypto/
│   ├── requirements.txt
│   ├── cli.py
│   ├── streamlit_app.py
│   └── crypto_engine/
│       ├── __init__.py
│       ├── base_cipher.py
│       ├── aes_cipher.py
│       ├── chacha20_cipher.py
│       ├── encryptor.py
│       └── decryptor.py
└── java_gui/
    └── src/
        └── com/
            └── kriptovideo/
                ├── Main.java
                ├── bridge/
                │   └── PythonCryptoBridge.java
                └── gui/
                    └── VideoCryptoFrame.java
```

---

## Cara Menjalankan Aplikasi

Jalankan perintah berikut dari root folder `KriptografiVideopython`:

### 1. Siapkan Environment Python
```powershell
python --version
python -m pip install -r python_crypto/requirements.txt
```

Pastikan `python --version` menampilkan Python yang benar. Jika Windows hanya
menampilkan pesan Microsoft Store atau `python` tidak ditemukan, instal Python
3 dari [python.org](https://www.python.org/downloads/windows/) dan centang
opsi **Add python.exe to PATH** saat instalasi. Tutup lalu buka kembali
terminal/Codex setelahnya.

### 2. Kompilasi dan Jalankan GUI Java Swing
```powershell
mkdir -Force java_gui/out
javac -d java_gui/out java_gui/src/com/kriptovideo/Main.java java_gui/src/com/kriptovideo/bridge/PythonCryptoBridge.java java_gui/src/com/kriptovideo/gui/VideoCryptoFrame.java
java -cp java_gui/out com.kriptovideo.Main
```

Pilih video, masukkan kunci teks Vigenere dan kunci AES-256 berupa 64 karakter
heksadesimal, lalu tekan **Enkripsi**. Hasilnya dibuat di folder yang sama
dengan nama `<video>.<ext>.enc`. Untuk memulihkannya, pilih file `.enc`, gunakan
kedua kunci yang sama, lalu tekan **Dekripsi**; hasilnya bernama
`<video>_decrypted.<ext>`.

## Uji Cepat dari Terminal

Sesudah dependensi terpasang, proses dapat diuji tanpa GUI:

```powershell
cd python_crypto
python cli.py --mode encrypt --input "C:\path\video.mp4" --key1 "KRIPTOGRAFI2024" --key2 "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
python cli.py --mode decrypt --input "C:\path\video.mp4.enc" --key1 "KRIPTOGRAFI2024" --key2 "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
```

Kedua kunci harus sama pada enkripsi dan dekripsi. Dekripsi dengan kunci AES
yang salah atau file yang diubah akan gagal demi menjaga integritas file asli.

## Menjalankan Versi Web

Instal dependensi, lalu jalankan server dari folder `python_crypto`:

```powershell
python -m pip install -r python_crypto/requirements.txt
cd python_crypto
python -m uvicorn web_app.main:app --reload
```

Buka `http://127.0.0.1:8000` di browser. Ukuran unggahan dibatasi 100 MB;
atur nilai lain bila diperlukan sebelum menjalankan server:

```powershell
$env:MAX_UPLOAD_BYTES = 209715200  # 200 MB
python -m uvicorn web_app.main:app --reload
```

Untuk mempertahankan tampilan yang ada di `web_app/static/index.html`, deploy
aplikasi FastAPI ini ke Render sebagai **Web Service**:

- Root directory: `python_crypto`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn web_app.main:app --host 0.0.0.0 --port $PORT`

Jangan deploy versi Streamlit jika ingin tampilan identik; Streamlit memakai
komponen UI sendiri. Versi Streamlit di bawah ini adalah alternatif dengan
tampilan berbeda.

## Alternatif: Deploy ke Streamlit Community Cloud

Tambahkan repository GitHub ke Streamlit Community Cloud, lalu isi **Main file
path** dengan `python_crypto/streamlit_app.py`. Gunakan branch yang berisi
aplikasi dan file `python_crypto/requirements.txt`; Streamlit akan memasang
dependensi dari file tersebut. Untuk menjalankan lokal:

```powershell
cd python_crypto
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

App Streamlit menyediakan enkripsi Vigenere + AES-256-GCM dan dekripsi file
`.enc`, dengan batas unggah 100 MB.
