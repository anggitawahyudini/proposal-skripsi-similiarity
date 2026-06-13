<div align="center">

  <h1>Similarity Skripsi</h1>

  <p>
    <b>Aplikasi deteksi kemiripan dokumen skripsi berbasis Flask, MongoDB, dan Sentence Transformer.</b>
  </p>

  <p>
    <img src="https://img.shields.io/badge/Theme-Pink-ff69b4?style=for-the-badge" alt="Pink theme">
    <img src="https://img.shields.io/badge/Python-3.9+-ff8cc6?style=for-the-badge&logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Flask-Web_App-f06292?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
    <img src="https://img.shields.io/badge/MongoDB-Database-ec407a?style=for-the-badge&logo=mongodb&logoColor=white" alt="MongoDB">
  </p>

</div>

---

## Tentang Aplikasi

Similarity Skripsi membantu membandingkan dokumen PDF dengan data dokumen yang sudah tersimpan di database. Sistem akan membaca isi PDF, memecah teks menjadi paragraf, membuat embedding, lalu menghitung tingkat kemiripan dokumen.

Fitur utama:

- Login dan register pengguna.
- Upload file PDF.
- Deteksi kemiripan dokumen.
- Bukti paragraf yang mirip.
- Seed data demo untuk penguji.

## Teknologi

| Bagian | Teknologi |
| --- | --- |
| Backend | Flask |
| Database | MongoDB Atlas |
| Machine Learning | Sentence Transformer |
| PDF Parser | pdfplumber |
| Similarity | Cosine Similarity |
| Environment | python-dotenv |

## Struktur Project

```text
.
|-- app.py
|-- import_seed.py
|-- requirements.txt
|-- .env.example
|-- seed_data/
|   |-- documents.json
|   |-- users.json
|   `-- manifest.json
`-- templates/
    |-- index.html
    |-- login.html
    `-- register.html
```

## Setup

### 1. Buat Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install Dependency

```powershell
pip install -r requirements.txt
```

### 3. Buat File Environment

```powershell
Copy-Item .env.example .env
```

Lalu isi `MONGO_URI` di file `.env` dengan koneksi MongoDB yang akan digunakan.

Contoh:

```env
SECRET_KEY=change-this-secret-key
MONGO_URI=mongodb+srv://username:password@cluster0.example.mongodb.net/?appName=Cluster0
MONGO_DB_NAME=skripsi_similarity_v2
```

## Import Data Demo

Project ini menyediakan data demo agar aplikasi bisa langsung dicoba oleh dosen penguji.

```powershell
python import_seed.py
```

Data demo akan dimasukkan ke database yang tertera pada `MONGO_DB_NAME`.

> Penting: proses import seed akan mengosongkan collection `documents` dan `users` pada database target sebelum mengisi data demo. Gunakan database khusus demo/pengujian.

## Akun Demo

| Email | Password |
| --- | --- |
| `demo@skripsi.local` | `demo12345` |

## Jalankan Aplikasi

```powershell
python app.py
```

Lalu buka alamat yang muncul di terminal, biasanya:

```text
http://127.0.0.1:5000
```

## Alur Penggunaan

1. Login menggunakan akun demo.
2. Upload dokumen skripsi dalam format PDF.
3. Sistem membaca teks PDF dan menghitung kemiripan.
4. Hasil similarity dan bukti paragraf akan tampil di dashboard.

## Catatan Keamanan

- File `.env` tidak perlu di-upload ke repository.
- Folder `.venv/` tidak perlu di-upload ke repository.
- Data mentah export database pribadi tidak disertakan.
- Folder `seed_data/` hanya berisi data demo yang disiapkan untuk pengujian.

---

<div align="center">
  <b>Made for skripsi demo and evaluation</b>
  <br>
  <span>Pink, simple, and ready to test.</span>
</div>
