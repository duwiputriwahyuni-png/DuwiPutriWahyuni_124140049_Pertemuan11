"use client";

// Halaman KRS (Next.js, Pertemuan 7) yang disambungkan ke API FastAPI P11.
// Salin berkas ini ke app/page.js pada proyek Next.js P7, jalankan API di
// http://localhost:8000 dan Next.js di http://localhost:3000.
// CORS di sisi FastAPI mengizinkan origin http://localhost:3000.

import { useEffect, useState } from "react";

const API = "http://localhost:8000";

export default function HalamanKrs() {
  const [matkul, setMatkul] = useState([]);
  const [form, setForm] = useState({ kode: "", nama: "", sks: "" });
  const [galat, setGalat] = useState({}); // pesan 422 per kolom, dari detail[].loc
  const [berhasil, setBerhasil] = useState("");

  async function muat() {
    const res = await fetch(`${API}/matkul`);
    setMatkul(await res.json());
  }

  useEffect(() => {
    muat();
  }, []);

  async function kirim(e) {
    e.preventDefault();
    setGalat({});
    setBerhasil("");
    const res = await fetch(`${API}/matkul`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...form, sks: Number(form.sks) }),
    });
    if (res.status === 201) {
      setBerhasil("Mata kuliah berhasil ditambahkan.");
      setForm({ kode: "", nama: "", sks: "" });
      muat();
      return;
    }
    const data = await res.json();
    if (res.status === 422 && Array.isArray(data.detail)) {
      // detail[0].loc = ["body", "sks"], detail[0].msg = pesan kesalahannya.
      const perKolom = {};
      for (const d of data.detail) {
        perKolom[d.loc[d.loc.length - 1]] = d.msg;
      }
      setGalat(perKolom);
    } else {
      setGalat({ umum: data.detail ?? "Terjadi kesalahan." });
    }
  }

  return (
    <main>
      <h1>Daftar Mata Kuliah</h1>
      <ul>
        {matkul.map((m) => (
          <li key={m.kode}>
            {m.kode} — {m.nama} ({m.sks} SKS)
          </li>
        ))}
      </ul>

      <h2>Tambah Mata Kuliah</h2>
      <form onSubmit={kirim}>
        <label>
          Kode
          <input
            value={form.kode}
            onChange={(e) => setForm({ ...form, kode: e.target.value })}
            placeholder="IF25-22014"
          />
        </label>
        {galat.kode && <p role="alert">{galat.kode}</p>}

        <label>
          Nama
          <input
            value={form.nama}
            onChange={(e) => setForm({ ...form, nama: e.target.value })}
          />
        </label>
        {galat.nama && <p role="alert">{galat.nama}</p>}

        <label>
          SKS
          <input
            type="number"
            value={form.sks}
            onChange={(e) => setForm({ ...form, sks: e.target.value })}
          />
        </label>
        {galat.sks && <p role="alert">{galat.sks}</p>}

        {galat.umum && <p role="alert">{galat.umum}</p>}
        {berhasil && <p>{berhasil}</p>}
        <button type="submit">Tambah</button>
      </form>
    </main>
  );
}
