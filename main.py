"""API KRS — Hands-on Pertemuan 11: Kerangka Kerja FastAPI.

IF25-22014 Pengembangan Aplikasi Web, Teknik Informatika ITERA.

Nilai dari NIM 124140049:
- A = digit terakhir NIM = 9, sehingga batas bawaan GET /matkul = 5 + A = 14.
- B = digit kedua dari belakang = 4.

Data disimpan di list Python (in-memory) sesuai starter; data hilang
saat server dimatikan dan akan diganti PostgreSQL pada Pertemuan 12.
"""

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

A = 9  # digit terakhir NIM 124140049
B = 4  # digit kedua dari belakang NIM 124140049

app = FastAPI(title="API KRS")

# Tingkat 3: izinkan halaman Next.js (P7) di localhost:3000 memanggil API ini.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA: list[dict] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


class MatkulIn(BaseModel):
    """Model masukan mata kuliah; Pydantic memvalidasinya sebelum handler jalan.

    Pelanggaran pola/panjang/rentang otomatis dibalas FastAPI dengan 422.
    """

    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", examples=["IF25-22014"])
    nama: str = Field(min_length=3, examples=["Pengembangan Aplikasi Web"])
    sks: int = Field(ge=1, le=6, examples=[3])


class MatkulOut(BaseModel):
    """Model keluaran: bentuk JSON yang dikembalikan API ke client."""

    kode: str
    nama: str
    sks: int


def cari(kode: str) -> dict | None:
    for matkul in DATA:
        if matkul["kode"] == kode:
            return matkul
    return None


@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str):
    return {"pesan": f"Halo, {nama}!"}


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(default=None, description="Saring mata kuliah dengan SKS ini"),
    batas: int = Query(default=5 + A, ge=1, description="Jumlah maksimum hasil (bawaan 5 + A)"),
):
    hasil = DATA
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:batas]


@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    matkul = cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    return matkul


@app.post("/matkul", status_code=201, response_model=MatkulOut)
def tambah_matkul(matkul: MatkulIn):
    if cari(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {matkul.kode} sudah ada")
    baru = matkul.model_dump()
    DATA.append(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, matkul: MatkulIn):
    lama = cari(kode)
    if lama is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    if matkul.kode != kode and cari(matkul.kode) is not None:
        raise HTTPException(status_code=409, detail=f"Kode {matkul.kode} sudah ada")
    lama.update(matkul.model_dump())
    return lama


@app.delete("/matkul/{kode}", status_code=204)
def hapus_matkul(kode: str):
    matkul = cari(kode)
    if matkul is None:
        raise HTTPException(status_code=404, detail=f"Mata kuliah {kode} tidak ditemukan")
    DATA.remove(matkul)
    return Response(status_code=204)
