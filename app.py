"""Portofolio Farhan - Flask backend (public page + admin dashboard with CRUD)."""
import os, sqlite3
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, g, jsonify)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ganti-secret-ini")
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portfolio.db")
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "admin123")

# kind -> label shown in the dashboard
KINDS = {"education": "Pendidikan", "experience": "Organisasi & Proyek",
         "project": "Portofolio", "hard_skill": "Hard Skill", "soft_skill": "Soft Skill"}

SEED = [  # (kind, title, subtitle, period, description, extra[image url])
 ("education", "Universitas Nahdlatul Ulama Yogyakarta", "S1 Informatika", "2025 — Sekarang", "", ""),
 ("education", "MAN 2 Surakarta", "Jurusan IPA", "2022 — 2025", "", ""),
 ("experience", "Manajemen Proyek MKDU & UNU Expo", "Dokumentasi & Desain Visual", "Februari 2026",
  "Mengelola dokumentasi tim dan administrasi sertifikasi pada proyek Pancasila, Spektrum, dan LSD yang berhasil meraih Juara 1.", ""),
 ("experience", "IPNU Mojolaban", "Jaringan Komunikasi & Informasi", "Juli 2023 — Maret 2025",
  "Mengelola komunikasi dan informasi organisasi.", ""),
 ("experience", "Paskibra MAN 2 Surakarta", "Hubungan Masyarakat", "Agustus 2023 — Juni 2024",
  "Menjaga hubungan antara tim dan masyarakat sekolah.", ""),
 ("project", "MKDU — Kolaborasi untuk prestasi", "Manajemen Proyek", "2026", "Dokumentasi dan sertifikasi proyek MKDU.", "https://picsum.photos/seed/mkdu/800/600"),
 ("project", "UNU Expo Yogyakarta", "Desain Visual", "2026", "Materi visual, logo, dan sertifikat untuk UNU Expo.", "https://picsum.photos/seed/expo/800/600"),
 ("project", "Komunikasi yang menghubungkan", "Media Sosial", "2024", "Konten media sosial IPNU Mojolaban.", "https://picsum.photos/seed/sosmed/800/600"),
 *[("hard_skill", s, "", "", "", "") for s in ("Microsoft Office", "Canva / Adobe", "Basic Copywriting", "Python Dasar", "Media Sosial")],
 *[("soft_skill", s, "", "", "", "") for s in ("Berpikir kritis", "Manajemen waktu", "Komunikasi efektif", "Kerja sama tim", "Cepat belajar")],
]

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB); g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d: d.close()

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT,
        kind TEXT NOT NULL, title TEXT NOT NULL, subtitle TEXT DEFAULT '', period TEXT DEFAULT '',
        description TEXT DEFAULT '', extra TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, email TEXT, body TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
    if not con.execute("SELECT 1 FROM items LIMIT 1").fetchone():
        con.executemany("INSERT INTO items(kind,title,subtitle,period,description,extra) VALUES(?,?,?,?,?,?)", SEED)
    con.commit(); con.close()

def login_required(f):
    @wraps(f)
    def w(*a, **k):
        return f(*a, **k) if session.get("admin") else redirect(url_for("login"))
    return w

# ---------- Public ----------
@app.route("/")
def index():
    rows = db().execute("SELECT * FROM items ORDER BY id").fetchall()
    data = {k: [r for r in rows if r["kind"] == k] for k in KINDS}
    return render_template("index.html", **data)

@app.post("/contact")
def contact():
    d = request.get_json(silent=True) or {}
    name, email, body = (d.get(k, "").strip() for k in ("name", "email", "body"))
    if not name or "@" not in email or len(body) < 10:
        return jsonify(ok=False, error="Data tidak valid."), 400
    db().execute("INSERT INTO messages(name,email,body) VALUES(?,?,?)", (name[:100], email[:120], body[:2000]))
    db().commit()
    return jsonify(ok=True)

# ---------- Admin ----------
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("u") == ADMIN_USER and request.form.get("p") == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Username atau password salah.", "danger")
    return render_template("login.html")

@app.get("/admin/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.get("/admin")
@login_required
def admin():
    items = db().execute("SELECT * FROM items ORDER BY kind, id").fetchall()
    edit = db().execute("SELECT * FROM items WHERE id=?", (request.args.get("edit", 0),)).fetchone()
    msgs = db().execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    return render_template("admin.html", items=items, edit=edit, msgs=msgs, kinds=KINDS)

@app.post("/admin/save")
@login_required
def save():
    f = {k: request.form.get(k, "").strip() for k in ("kind", "title", "subtitle", "period", "description", "extra")}
    iid = request.form.get("id")
    err = None
    if f["kind"] not in KINDS: err = "Kategori tidak valid."
    elif not f["title"] or len(f["title"]) > 120: err = "Judul wajib diisi (maks. 120 karakter)."
    elif f["extra"] and not f["extra"].startswith(("http://", "https://")): err = "URL gambar harus diawali http(s)://"
    if err:
        flash(err, "danger"); return redirect(url_for("admin", edit=iid or 0))
    vals = (f["kind"], f["title"], f["subtitle"], f["period"], f["description"], f["extra"])
    if iid:  # UPDATE
        db().execute("UPDATE items SET kind=?,title=?,subtitle=?,period=?,description=?,extra=? WHERE id=?", vals + (iid,))
        flash("Data diperbarui.", "success")
    else:    # CREATE
        db().execute("INSERT INTO items(kind,title,subtitle,period,description,extra) VALUES(?,?,?,?,?,?)", vals)
        flash("Data ditambahkan.", "success")
    db().commit()
    return redirect(url_for("admin"))

@app.post("/admin/delete/<int:iid>")
@login_required
def delete(iid):
    db().execute("DELETE FROM items WHERE id=?", (iid,)); db().commit()
    flash("Data dihapus.", "success")
    return redirect(url_for("admin"))

@app.post("/admin/message/<int:mid>/delete")
@login_required
def delete_message(mid):
    db().execute("DELETE FROM messages WHERE id=?", (mid,)); db().commit()
    return redirect(url_for("admin"))

init_db()
if __name__ == "__main__":
    app.run(debug=True)
