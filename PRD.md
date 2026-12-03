# Product Requirements Document (PRD)
## Aplikasi Enkripsi & Dekripsi File Video (Python Crypto Engine + Java Swing GUI)

---

## 1. Ringkasan Proyek
**Nama Proyek:** KriptoVideo  
**Jenis Proyek:** Tugas Kuliah Kriptografi File  
**Arsitektur:** Hybrid Desktop Application  
- **Frontend (GUI):** Java Swing (`java_gui`)  
- **Backend (Engine Kriptografi):** Python 3 (`python_crypto`)  

Aplikasi ini memungkinkan pengguna mengenkripsi dan mendekripsi file video (seperti `.mp4`, `.mkv`, `.avi`, `.mov`) menggunakan minimal **2 algoritma kriptografi** simetris. File hasil enkripsi tidak dapat diputar sebelum didekripsi kembali menggunakan algoritma dan kunci yang tepat, dan setelah didekripsi file video harus dapat diputar ulang secara normal tanpa kerusakan data (integritas byte 100% terjaga).

---

## 2. Tujuan & Ruang Lingkup

### 2.1 Tujuan Utama
1. Mengimplementasikan mekanisme enkripsi dan dekripsi file biner berukuran relatif besar (file video).
2. Menyediakan minimal 2 pilihan algoritma kriptografi yang terpisah secara modular.
3. Menjamin file hasil dekripsi identik secara bit/byte dengan file video asli sehingga dapat diputar kembali oleh pemutar media (VLC, Windows Media Player, dll.).
4. Menyediakan antarmuka desktop yang sederhana dan terpisah dari logika kriptografi menggunakan Java Swing.

### 2.2 Ketentuan & Batasan Tugas
- Bahasa inti proses kriptografi: **Python 3**.
- Antarmuka pengguna (GUI): **Java Swing** (terhubung ke Python CLI melalui `ProcessBuilder`).
- Format file target: Ekstensi video (`.mp4`, `.avi`, `.mkv`, `.mov`, `.wmv`).
- Minimal 2 algoritma kriptografi (Rancangan awal: **AES** dan **ChaCha20**).
- Pemisahan class yang jelas antara **GUI**, **Proses Enkripsi**, dan **Proses Dekripsi**.

---

## 3. Kebutuhan Fungsional (Functional Requirements)

| ID | Fitur | Deskripsi | Prioritas |
|---|---|---|---|
| FR-01 | Browse File Video | Pengguna dapat memilih file video dari sistem file menggunakan dialog *File Chooser* dengan filter ekstensi video (untuk enkripsi) dan file terenkripsi `.enc` (untuk dekripsi). | Tinggi |
| FR-02 | Pemilihan Algoritma | Pengguna dapat memilih minimal 2 algoritma kriptografi dari *dropdown* (`AES`, `ChaCha20`). | Tinggi |
| FR-03 | Input Kunci Enkripsi | Pengguna dapat memasukkan kunci (password/passphrase atau key) melalui field input yang aman. | Tinggi |
| FR-04 | Proses Enkripsi | Menekan tombol **Enkripsi** akan memvalidasi input, menjalankan engine Python `VideoEncryptor`, menghasilkan file terenkripsi (misal `video.mp4.enc`), dan menjaga integritas metadata. | Tinggi |
| FR-05 | Proses Dekripsi | Menekan tombol **Dekripsi** akan memvalidasi input, menjalankan engine Python `VideoDecryptor`, dan mengembalikan file menjadi video asli yang dapat diputar (`video_decrypted.mp4` atau sesuai ekstensi awal). | Tinggi |
| FR-06 | Status Proses | Label status menampilkan kondisi proses secara *real-time* (misal: *Siap*, *Memproses enkripsi...*, *Berhasil*, atau *Gagal: Kunci salah / format tidak valid*). | Tinggi |
| FR-07 | Pemisahan Komponen | Class GUI, Bridge/Runner, Encryptor, Decryptor, dan masing-masing Algoritma berada di file/class terpisah. | Tinggi |

---

## 4. Kebutuhan Non-Fungsional (Non-Functional Requirements)

1. **Integritas Data & Playability:**  
   File video hasil dekripsi harus memiliki checksum (misal SHA-256) yang sama persis dengan file video asli sebelum enkripsi agar container video (atom `moov`/`mdat` pada MP4) tidak korup dan video dapat diputar normal.
2. **Keamanan & Penanganan Kunci:**  
   - Kunci input pengguna sebaiknya diturunkan menggunakan *Key Derivation Function* (KDF) seperti **PBKDF2** atau **SHA-256** dengan *salt* acak untuk menyesuaikan panjang kunci yang dibutuhkan algoritma (misal 32 byte untuk AES-256 / ChaCha20).
   - Setiap proses enkripsi harus menghasilkan **IV / Nonce** acak yang unik dan disimpan di header file terenkripsi agar proses dekripsi dapat membacanya kembali.
3. **Efisiensi Memori (Chunking / Streaming):**  
   File video dapat berukuran puluhan hingga ratusan MB. Engine Python direkomendasikan membaca dan memproses file secara bertahap (*chunked I/O*) atau terstruktur agar tidak membebani RAM secara berlebihan.
4. **Responsivitas GUI:**  
   Eksekusi proses Python dari Java Swing dijalankan di *background thread* (`SwingWorker`) agar tampilan GUI tidak *freeze* saat mengenkripsi/mendekripsi file video besar.

---

## 5. Rancangan Format File Terenkripsi (Draft)

Agar program dapat mengenali algoritma dan mengembalikan ekstensi video asli saat dekripsi, file terenkripsi (`.enc`) dirancang memiliki struktur header sederhana di awal file:

```text
[ MAGIC BYTES (4 byte: b"KVID") ]
[ PANJANG EKSTENSI ASLI (1 byte) ] + [ EKSTENSI ASLI (mis. ".mp4") ]
[ SALT (16 byte) ]
[ IV / NONCE (16 byte untuk AES atau 12/16 byte untuk ChaCha20) ]
[ TAG AUTENTIKASI (opsional, mis. 16 byte jika memakai mode GCM/Poly1305) ]
[ CIPHERTEXT VIDEO BYTES (...) ]
```

> **Catatan:** Struktur detail header dapat disesuaikan saat tahap implementasi di `VideoEncryptor` dan `VideoDecryptor`.

---

## 6. Rancangan Antarmuka Awal (GUI Wireframe)

```text
+----------------------------------------------------------+
|         Aplikasi Kriptografi File Video (KriptoVideo)    |
+----------------------------------------------------------+
| File Video    : [ C:\path\ke\sample.mp4       ] [Browse] |
| Algoritma     : [ AES-256-GCM               v ]          |
| Kunci         : [ *************************** ]          |
|                                                          |
|          [   Enkripsi   ]     [   Dekripsi   ]           |
|                                                          |
| Status        : Siap. Pilih file video untuk memulai.    |
+----------------------------------------------------------+
```

---

## 7. Rencana Tahapan Pengerjaan (Roadmap)

1. **Tahap 1 — Persiapan Lingkungan & Pengujian Kerangka Awal:**
   - Memastikan Python 3 dan Java JDK (minimal JDK 11/17) terinstal.
   - Menginstal library kriptografi Python (`cryptography` atau `pycryptodome`).
   - Memahami alur pemanggilan dari Java Swing ke Python CLI dan menguji bahwa UI muncul serta tombol terhubung ke CLI.
2. **Tahap 2 — Implementasi Algoritma 1 (AES):**
   - Mengisi `TODO` pada `aes_cipher.py` (KDF, IV/Nonce, enkripsi & dekripsi).
3. **Tahap 3 — Implementasi Algoritma 2 (ChaCha20):**
   - Mengisi `TODO` pada `chacha20_cipher.py`.
4. **Tahap 4 — Implementasi Orkestrasi File Video (`VideoEncryptor` & `VideoDecryptor`):**
   - Mengisi `TODO` pembacaan/penulisan file biner video + header metadata agar video hasil dekripsi dapat diputar kembali.
5. **Tahap 5 — Pengujian End-to-End:**
   - Uji enkripsi file `.mp4`, verifikasi file `.enc` tidak dapat diputar.
   - Uji dekripsi dengan kunci benar (video dapat diputar normal & ukuran/hash identik).
   - Uji dekripsi dengan kunci salah (status gagal ditampilkan rapi di GUI).
