from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def setup_function():
    main.DATA.clear()
    main.DATA.extend(
        [
            {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
            {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
            {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
            {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
        ]
    )


def test_beranda():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"pesan": "API KRS berjalan"}


def test_daftar_dan_saring_sks():
    assert len(client.get("/matkul").json()) == 4
    hasil = client.get("/matkul", params={"sks": 2}).json()
    assert [m["kode"] for m in hasil] == ["IF25-21099"]
    assert len(client.get("/matkul", params={"batas": 2}).json()) == 2


def test_detail_dan_404():
    assert client.get("/matkul/IF25-22014").status_code == 200
    r = client.get("/matkul/IF25-99999")
    assert r.status_code == 404
    assert "tidak ditemukan" in r.json()["detail"]


def test_post_201_dan_409():
    baru = {"kode": "IF25-22020", "nama": "Kecerdasan Buatan", "sks": 3}
    r = client.post("/matkul", json=baru)
    assert r.status_code == 201
    assert r.json() == baru
    assert client.post("/matkul", json=baru).status_code == 409


def test_post_422_sks_9():
    r = client.post(
        "/matkul",
        json={"kode": "IF25-22021", "nama": "Sistem Operasi", "sks": 9},
    )
    assert r.status_code == 422
    assert r.json()["detail"][0]["msg"]


def test_post_422_pola_kode_dan_nama_pendek():
    assert (
        client.post(
            "/matkul", json={"kode": "XX-1", "nama": "Sistem Operasi", "sks": 3}
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/matkul", json={"kode": "IF25-22022", "nama": "SO", "sks": 3}
        ).status_code
        == 422
    )


def test_put_dan_delete():
    r = client.put(
        "/matkul/IF25-21099",
        json={"kode": "IF25-21099", "nama": "Kerja Praktik Lapangan", "sks": 2},
    )
    assert r.status_code == 200
    assert r.json()["nama"] == "Kerja Praktik Lapangan"

    assert client.delete("/matkul/IF25-21099").status_code == 204
    assert client.get("/matkul/IF25-21099").status_code == 404
    assert client.delete("/matkul/IF25-21099").status_code == 404


def test_cors_untuk_nextjs():
    r = client.get("/matkul", headers={"Origin": "http://localhost:3000"})
    assert r.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_halo():
    r = client.get("/halo/Duwi")
    assert r.status_code == 200
    assert r.json() == {"pesan": "Halo, Duwi!"}


def test_query_sks_bukan_angka_422():
    r = client.get("/matkul", params={"sks": "tiga"})
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["query", "sks"]
