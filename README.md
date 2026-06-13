# Aplikasi Similarity Skripsi

## Setup

1. Buat virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependency:

```powershell
pip install -r requirements.txt
```

3. Salin file environment:

```powershell
Copy-Item .env.example .env
```

4. Isi `MONGO_URI` di `.env` dengan koneksi MongoDB yang akan dipakai.

## Import Data Demo

```powershell
python import_seed.py
```

Akun demo:

- Email: `demo@skripsi.local`
- Password: `demo12345`

## Jalankan Aplikasi

```powershell
python app.py
```

Lalu buka alamat yang muncul di terminal, biasanya `http://127.0.0.1:5000`.
