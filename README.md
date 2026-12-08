# API KRS — Hands-on Pertemuan 11: Kerangka Kerja FastAPI

IF25-22014 Pengembangan Aplikasi Web · Teknik Informatika, Institut Teknologi Sumatera

Membangun API mata kuliah dengan FastAPI dari starter
[`informatika-itera/IF25-22014-Pengembangan-Aplikasi-Web`](https://github.com/informatika-itera/IF25-22014-Pengembangan-Aplikasi-Web)
(`02 Hands-on/P11 - FastAPI - Hands-on/starter/`).

- Nama: Duwi Putri Wahyuni
- NIM: 124140049 → A = 9 (digit terakhir), B = 4 (digit kedua dari belakang)
- Batas bawaan `GET /matkul` adalah 5 + A = **14**

## Menjalankan

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
fastapi dev main.py
```

Buka dokumentasi interaktif di <http://localhost:8000/docs> untuk mencoba
setiap endpoint. Data disimpan di list Python dan hilang saat server
dimatikan; Pertemuan 12 menggantinya dengan PostgreSQL.

## Endpoint

| Metode | Path | Keterangan | Kode status |
|---|---|---|---|
| GET | `/` | Pesan bahwa API berjalan | 200 |
| GET | `/matkul` | Daftar mata kuliah; query `sks` (opsional) menyaring, `batas` membatasi hasil (bawaan 14) | 200 |
| GET | `/matkul/{kode}` | Detail satu mata kuliah | 200, 404 bila tidak ada |
| POST | `/matkul` | Tambah mata kuliah (validasi model `MatkulIn`) | 201, 409 bila kode sudah ada, 422 bila tidak valid |
| PUT | `/matkul/{kode}` | Ubah mata kuliah | 200, 404, 409, 422 |
| DELETE | `/matkul/{kode}` | Hapus mata kuliah | 204, 404 bila tidak ada |

Model `MatkulIn` (Pydantic): `kode` berpola `IF00-00000`
(`^IF\d{2}-\d{5}$`), `nama` minimal 3 huruf, `sks` antara 1 sampai 6.
Pelanggaran validasi otomatis dibalas **422**, misalnya saat SKS diisi 9 —
pesannya tersedia di `detail[0].msg` untuk ditampilkan di dekat kolom
formulir.

## CORS (Tingkat 3)

`CORSMiddleware` mengizinkan origin `http://localhost:3000`, sehingga
halaman Next.js dari Pertemuan 7 bisa mengambil data dari
`http://localhost:8000/matkul` dan mengirim POST dari formulirnya.

## Pengujian

```bash
pip install pytest httpx
pytest -q
```

Pengujian di `test_main.py` memeriksa daftar dan penyaringan SKS, detail
dan 404, POST 201/409/422, PUT, DELETE 204, serta header CORS.
