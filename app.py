from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from pymongo import MongoClient
import pdfplumber
from dotenv import load_dotenv
from io import BytesIO
import os
import re

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")
bcrypt = Bcrypt(app)

mongo_uri = os.getenv("MONGO_URI")
if not mongo_uri:
    raise RuntimeError("MONGO_URI belum diatur. Isi file .env terlebih dahulu.")

client = MongoClient(mongo_uri)

database = client[os.getenv("MONGO_DB_NAME", "skripsi_similarity_v2")]
koleksi_dokumen = database["documents"]
koleksi_user = database["users"]

model_sbert = SentenceTransformer('all-MiniLM-L6-v2')

# =========================
# UTIL
# =========================
def ubah_ke_2d(data):
    data = np.array(data)
    if data.ndim == 1:
        data = data.reshape(1, -1)
    return data


def ambil_teks_pdf(stream):
    teks = ""
    with pdfplumber.open(stream) as pdf:
        for halaman in pdf.pages:
            isi = halaman.extract_text()
            if isi:
                teks += isi + "\n"
    return teks


def pisah_paragraf(teks):
    teks = teks.replace('\r', '')
    teks = teks.replace('\n', ' ')
    words = teks.split()

    hasil = []
    for i in range(0, len(words), 150):
        hasil.append(" ".join(words[i:i+150]))

    return hasil if hasil else [teks]


# =========================
# FILTER PARAGRAF
# =========================
def paragraf_struktural(p):
    frasa_tidak_perlu = [
        "berdasarkan hasil penelitian","penulis menyadari",
        "masih jauh dari sempurna","rahmat dan karunia",
        "ucapan terima kasih","gambar ","tabel ",
        "bab ","daftar pustaka","kata pengantar","dapat disimpulkan"
    ]
    return len(p.split()) < 8 or any(f in p.lower() for f in frasa_tidak_perlu)


kata_stop = {"dan","yang","di","ke","dari","untuk","pada","dengan","sebagai",
             "adalah","ini","itu","dalam","oleh","atau","karena","bahwa"}


def ada_kata_penting(p1, p2):
    w1 = {w for w in p1.lower().split() if w not in kata_stop}
    w2 = {w for w in p2.lower().split() if w not in kata_stop}
    return len(w1.intersection(w2)) >= 10


# =========================
# BAB DETECTION
# =========================
BAB_POLA = [
    (r'pendahuluan|bab\s*i', "Pendahuluan"),
    (r'latar\s*belakang', "Latar Belakang"),
    (r'rumusan\s*masalah', "Rumusan Masalah"),
    (r'tujuan', "Tujuan Penelitian"),
    (r'tinjauan\s*pustaka|kajian\s*teori', "Tinjauan Pustaka"),
    (r'metod', "Metodologi"),
    (r'hasil.*pembahasan', "Hasil & Pembahasan"),
    (r'pembahasan', "Pembahasan"),
    (r'kesimpulan|saran', "Kesimpulan & Saran"),
    (r'daftar\s*pustaka|referensi', "Daftar Pustaka"),
    (r'kata\s*pengantar', "Kata Pengantar"),
    (r'abstrak|abstract', "Abstrak"),
]


def deteksi_bab(teks: str) -> str:
    t = teks.lower()[:200]
    for pola, nama in BAB_POLA:
        if re.search(pola, t):
            return nama
    return "Isi"


# =========================
# ROUTES
# =========================
@app.route('/')
def beranda():
    return redirect(url_for('login'))


@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = koleksi_user.find_one({"email": email})

        if user and bcrypt.check_password_hash(user['password'], password):
            session['user'] = user['name']
            return redirect(url_for('dashboard'))

        return "Login gagal"

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')


@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        nama = request.form['name']
        email = request.form['email']
        password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

        koleksi_user.insert_one({
            "name": nama,
            "email": email,
            "password": password
        })

        return redirect(url_for('login'))

    return render_template('register.html')


# =========================
# UPLOAD + DETEKSI
# =========================
@app.route('/upload', methods=['POST'])
def upload():

    if 'user' not in session:
        return redirect(url_for('login'))

    file = request.files['file']

    # =========================
    # VALIDASI FILE PDF
    # =========================
    if file.filename == "":
        flash("Tidak ada file yang dipilih!", "danger")
        return redirect(url_for('dashboard'))

    if not file.filename.lower().endswith('.pdf'):
        flash("File harus berformat PDF!", "danger")
        return redirect(url_for('dashboard'))

    nama_file = file.filename

    try:
        teks = ambil_teks_pdf(BytesIO(file.read()))
    except Exception as e:
        flash(f"Gagal membaca file PDF: {str(e)}", "danger")
        return redirect(url_for('dashboard'))

    if not teks.strip():
        flash("File tidak mengandung teks!", "danger")
        return redirect(url_for('dashboard'))

    # =========================
    # EMBEDDING
    # =========================
    daftar_paragraf = pisah_paragraf(teks)

    embedding_paragraf_baru = ubah_ke_2d(
        model_sbert.encode(daftar_paragraf, convert_to_numpy=True, normalize_embeddings=True)
    )

    embedding_dokumen_baru = ubah_ke_2d(
        model_sbert.encode([teks], convert_to_numpy=True, normalize_embeddings=True)
    )

    hasil_dict = {}
    bukti = []

    # =========================
    # COMPARISON
    # =========================
    for dok in koleksi_dokumen.find():

        if not dok.get("embedding"):
            continue

        teks_lama = dok["text"]
        paragraf_lama = pisah_paragraf(teks_lama)

        embedding_paragraf_lama = ubah_ke_2d(dok["embedding"])
        embedding_dokumen_lama = ubah_ke_2d(dok["doc_embedding"])
        
        

        skor_topik = cosine_similarity(
            embedding_dokumen_baru, embedding_dokumen_lama
        )[0][0]
        if skor_topik < 0.55:
         continue 
        matriks_sim = cosine_similarity(
            embedding_paragraf_baru,
            embedding_paragraf_lama
        )

        skor_total = matriks_sim.max(axis=1).mean()

        # =========================
        # STATUS
        # =========================
        if skor_total > 0.85:
            status = "Sangat Mirip"
        elif skor_total > 0.75:
            status = "Mirip"
        elif skor_total > 0.55:
            status = "Tidak Mirip (Original)"
        else:
            status = "Tidak Mirip"

        hasil_dict[dok["nama_file"]] = {
            "file": dok["nama_file"],
            "score": round(float(skor_total), 3),
            "percent": round(skor_total * 100, 2),
            "status": status
        }

        # =========================
        # EVIDENCE
        # =========================
        rows = matriks_sim.shape[0]
        cols = matriks_sim.shape[1]

        for i in range(rows):
            if i >= len(daftar_paragraf):
                break

            p_baru = daftar_paragraf[i]

            best_score = 0
            best_match = None
            best_j = -1

            for j in range(cols):
                if j >= len(paragraf_lama):
                    break

                p_lama = paragraf_lama[j]
                skor = matriks_sim[i][j]

                if skor < 0.80:
                    continue
                if paragraf_struktural(p_baru) or paragraf_struktural(p_lama):
                    continue
                if not ada_kata_penting(p_baru, p_lama):
                    continue

                if skor > best_score:
                    best_score = skor
                    best_match = p_lama
                    best_j = j

            if best_score >= 0.80 and best_match:
                bukti.append({
                    "dokumen": dok["nama_file"],
                    "bab_baru": deteksi_bab(p_baru),
                    "bab_lama": deteksi_bab(best_match),
                    "index_baru": i + 1,
                    "index_lama": best_j + 1,
                    "paragraf_baru": p_baru,
                    "paragraf_lama": best_match,
                    "score": round(float(best_score), 3)
                })

    # =========================
    # SAVE DATABASE
    # =========================
    if not koleksi_dokumen.find_one({"nama_file": nama_file}):
        koleksi_dokumen.insert_one({
            "nama_file": nama_file,
            "text": teks,
            "embedding": embedding_paragraf_baru.tolist(),
            "doc_embedding": embedding_dokumen_baru.tolist()
        })

    # =========================
    # TOP-N FILTER
    # =========================
    hasil_sorted = sorted(
        hasil_dict.values(),
        key=lambda x: x["score"],
        reverse=True
    )

    top_hasil = hasil_sorted[:5]

    return render_template(
        'index.html',
        results=top_hasil,
        evidence=bukti
    )


if __name__ == '__main__':
    app.run(debug=True)
