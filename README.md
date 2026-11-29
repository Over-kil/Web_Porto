# Portofolio Farhan

Situs portofolio/CV dinamis: halaman publik satu halaman (scroll halus antar section) dan dashboard admin untuk mengelola konten.

## Fitur
- Halaman publik: hero, tentang, timeline pendidikan & organisasi, galeri portofolio dengan lightbox, keahlian, form kontak (validasi klien & server), animasi fade-in, parallax, tombol kembali ke atas, menu hamburger.
- Dashboard admin (`/admin`): CRUD pendidikan, organisasi/proyek, portofolio, hard skill, soft skill; lihat & hapus pesan masuk.
- Backend Flask + SQLite (dibuat otomatis, berisi data awal).

## Menjalankan secara lokal
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Buka http://127.0.0.1:5000 — admin di http://127.0.0.1:5000/admin/login

Login bawaan: `admin` / `admin123`. Ganti lewat variabel lingkungan `ADMIN_USER`, `ADMIN_PASS`, dan `SECRET_KEY` sebelum dipublikasikan.

## Struktur
```
app.py              # route, database, CRUD, validasi
templates/          # index.html, admin.html, login.html
static/css/style.css
static/js/main.js
```
