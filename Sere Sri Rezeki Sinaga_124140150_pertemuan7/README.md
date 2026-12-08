# Pertemuan 7 — BookstoreAPI

REST API toko buku menggunakan **Pyramid + SQLAlchemy + Alembic + Marshmallow + PostgreSQL**, dengan dua model berelasi: **Category** dan **Book**.

## 1. Identitas Praktikan

| | |
|---|---|
| Nama | Sere Sri Rezeki Sinaga |
| NIM | 124140150 |
| Mata Kuliah | Pengembangan Aplikasi Web 
| Pertemuan | 7 — Basis Data: SQLAlchemy, Alembic & Pyramid |
| Kelas | RA |

## 2. Deskripsi Relasi Model

Relasi **one-to-many**: satu kategori memiliki banyak buku.

```
categories (1) ────────< (N) books
  id (PK)                    id (PK)
  name (unique)              title, author, description
  description                price, stock
  is_active                  isbn (unique)
  created_at, updated_at     category_id (FK -> categories.id, NOT NULL)
                             is_active, created_at, updated_at
```

- `Category.books` dan `Book.category` dihubungkan dengan `relationship(..., back_populates=...)`.
- `Book.category_id` adalah `ForeignKey('categories.id')`.
- Respons buku menampilkan ringkasan kategori (`"category": {"id": 1, "name": "Teknologi"}`).

### Aturan bisnis (service layer)

- Nama kategori dan ISBN buku harus unik.
- Buku hanya bisa dibuat atau dipindahkan ke kategori yang **ada dan aktif**.
- Kategori **tidak bisa dihapus** selama masih memiliki buku aktif.
- Penghapusan bersifat **soft delete** (`is_active = False`).
- ISBN buku tidak dapat diubah setelah dibuat.

## 3. Arsitektur dan Struktur Proyek

Alur permintaan: **View → Schema (Marshmallow) → Service → Model → PostgreSQL**.

```
bookstore_api/
├── development.ini / production.ini / testing.ini
├── requirements.txt, setup.py, pytest.ini, .env.example, .gitignore
├── bookstore_api/
│   ├── __init__.py             # entry point aplikasi + CORS
│   ├── routes.py               # daftar route
│   ├── models/                 # meta, base, category, book
│   ├── schemas/                # validasi Marshmallow
│   ├── services/               # CategoryService, BookService (logika bisnis)
│   ├── views/                  # endpoint category, book, cors
│   ├── alembic/                # env.py + versions/ (migrasi)
│   └── scripts/initialize_db.py  # seeding data awal
└── tests/                      # pytest: model, categories, books
```

## 4. Instalasi dan Konfigurasi `.env`

Prasyarat: Python 3.10+ dan PostgreSQL.

```bash
cd bookstore_api
python -m venv venv
source venv/bin/activate          # Windows (PowerShell): venv\Scripts\activate
pip install -e ".[testing]"
```

Salin file contoh konfigurasi:

```bash
cp .env.example .env              # Windows: copy .env.example .env
```

Isi `.env` dengan data PostgreSQL milik sendiri (password harus sama dengan password PostgreSQL di komputer Anda):

```ini
DB_USER=postgres
DB_PASSWORD=isi_password_postgres_anda
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bookstore_api_db
```

Buat database:

```bash
psql -U postgres -h localhost -c "CREATE DATABASE bookstore_api_db;"
```

Alternatif dengan Docker:

```bash
docker run --name pg-bookstore-api -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=bookstore_api_db -p 5432:5432 -d postgres:15
```

## 5. Migrasi Alembic

Jalankan dari folder `bookstore_api` (sejajar dengan `development.ini`):

```bash
alembic -c development.ini upgrade head      # terapkan migrasi
alembic -c development.ini current           # cek revisi aktif
alembic -c development.ini downgrade -1      # rollback satu revisi

# jika model diubah:
alembic -c development.ini revision --autogenerate -m "pesan"
```

Isi data awal (2 kategori dan 2 buku, aman dijalankan berulang):

```bash
python -m bookstore_api.scripts.initialize_db
```

## 6. Menjalankan Server

```bash
pserve development.ini
```

API berjalan di `http://localhost:6543`.

## 7. Menjalankan Pytest

Tes memakai SQLite in-memory sehingga database PostgreSQL tidak tersentuh dan PostgreSQL tidak perlu menyala.

```bash
pytest
```

Hasil yang diharapkan: `23 passed`. Cakupan tes: model dan relasi, seluruh CRUD categories dan books, validasi Marshmallow, aturan bisnis (ISBN duplikat, kategori tidak valid, hapus kategori yang masih berisi buku), dan CORS.

## 8. Daftar Endpoint

| Method | Endpoint | Fungsi | Sukses |
|---|---|---|---|
| GET | `/api/v1/categories` | Daftar kategori aktif | 200 |
| POST | `/api/v1/categories` | Buat kategori | 201 |
| GET | `/api/v1/categories/{id}` | Detail kategori | 200 |
| PUT | `/api/v1/categories/{id}` | Ubah kategori (parsial) | 200 |
| DELETE | `/api/v1/categories/{id}` | Soft delete kategori | 204 |
| GET | `/api/v1/categories/{id}/books` | Buku aktif dalam kategori | 200 |
| GET | `/api/v1/books` | Daftar buku aktif (`?category_id=`) | 200 |
| POST | `/api/v1/books` | Buat buku | 201 |
| GET | `/api/v1/books/{id}` | Detail buku + kategori | 200 |
| PUT | `/api/v1/books/{id}` | Ubah buku (parsial) | 200 |
| DELETE | `/api/v1/books/{id}` | Soft delete buku | 204 |

Kode error: `400` (validasi atau aturan bisnis, body `{"errors": {...}}`) dan `404` (data tidak ditemukan).

### Contoh pemanggilan (PowerShell)

```powershell
# buat kategori
Invoke-RestMethod -Method Post -Uri http://localhost:6543/api/v1/categories -ContentType "application/json" -Body '{"name":"Fiksi"}'

# buat buku
Invoke-RestMethod -Method Post -Uri http://localhost:6543/api/v1/books -ContentType "application/json" -Body '{"title":"Laskar Pelangi","author":"Andrea Hirata","price":85000,"stock":10,"isbn":"9789793062792","category_id":1}'

# daftar buku, ubah, hapus
Invoke-RestMethod http://localhost:6543/api/v1/books
Invoke-RestMethod -Method Put -Uri http://localhost:6543/api/v1/books/1 -ContentType "application/json" -Body '{"price":90000}'
Invoke-RestMethod -Method Delete -Uri http://localhost:6543/api/v1/books/1
```

### Contoh `curl` (Linux/macOS)

```bash
curl -X POST http://localhost:6543/api/v1/categories \
  -H "Content-Type: application/json" \
  -d '{"name": "Fiksi"}'
```

## 9. Bukti Pengujian (Screenshot)

### 9.1 Pytest: seluruh tes lulus

![Hasil pytest](screenshots/01-pytest.png)

### 9.2 Migrasi Alembic

![Migrasi Alembic](screenshots/02-alembic.png)

### 9.3 Server berjalan dan data awal (seeding)

![Server pserve](screenshots/03-server.png)

### 9.4 GET `/api/v1/books`: buku beserta kategori (bukti relasi)

![GET books](screenshots/04-get-books.png)

### 9.5 POST berhasil

![POST berhasil](screenshots/05-post-berhasil.png)

### 9.6 Validasi Marshmallow gagal (400)

![Error validasi](screenshots/06-error-validasi.png)

### 9.7 Aturan bisnis: ISBN duplikat (400)

![ISBN duplikat](screenshots/07-error-isbn-duplikat.png)

### 9.8 Aturan bisnis: kategori tidak ada (400)

![Kategori tidak ada](screenshots/08-error-kategori-tidak-ada.png)

### 9.9 Data tidak ditemukan (404)

![Error 404](screenshots/09-error-404.png)

## 10. Frontend React (Bonus)

Bagian bonus tidak dikerjakan pada pengumpulan ini. CORS pada API sudah aktif sehingga API siap dipakai frontend di `http://localhost:5173`.

## 11. Catatan Teknis

- Driver database: `postgresql+psycopg2`.
- `venv/`, `.env`, `__pycache__/`, dan `node_modules/` terdaftar di `.gitignore` dan tidak diunggah.
- Konfigurasi database dibaca dari `.env`, bukan ditulis langsung di kode.