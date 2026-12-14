"""
Migrasi tabel pemakaian (MySQL) ke measurement pemakaian_listrik (InfluxDB).

Satu file penuh: konfigurasi, pemetaan, validasi, penulisan, dan verifikasi.

PERINGATAN: file ini berisi token InfluxDB langsung di dalam kode.
Jangan di-push ke repository GitHub yang bersifat publik. Jika token sudah
pernah ikut ter-upload, buat ulang token di InfluxDB.

Cara menjalankan:
    pip install mysql-connector-python influxdb-client
    python migrasi_satu_file.py

Skrip ini tidak menghapus data. Titik diidentifikasi oleh measurement,
tag, dan timestamp, jadi menjalankan ulang hanya menimpa titik yang sama.
"""

from datetime import datetime, timezone, timedelta

import mysql.connector
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS


# ==========================================
# 1. KONFIGURASI
# ==========================================

WIB = timezone(timedelta(hours=7))

# MySQL (sumber)
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "db_monitoring_listrik",
}

# InfluxDB (tujuan)
INFLUX_URL = "http://localhost:8086"
INFLUX_TOKEN = "eMHQoN2XVSzHqCqhWvPE0MZr8OwW64dxdbRI_3dHnlbERzLk77tW2G2KlLHRDgvi3i_WX-dWTIjSqXQJX-njKg=="
INFLUX_ORG = "kampus"
INFLUX_BUCKET = "monitoring_listrik"

MEASUREMENT = "pemakaian_listrik"
DEMO_PERANGKAT = "999"   # id khusus data demo CRUD, dikecualikan saat verifikasi
BATCH_SIZE = 5000


# ==========================================
# 2. PEMETAAN (sesuai mapping.md)
# ==========================================

def buat_point(id_perangkat, id_ruangan, kode_ruangan, id_jenis,
               waktu_wib, energi_kwh, daya_watt):
    """
    Satu baris MySQL menjadi satu point InfluxDB:
    - tag   : id_perangkat, id_ruangan, kode_ruangan, id_jenis (string)
    - field : energi_kwh, daya_watt (float)
    - time  : waktu_catat dianggap WIB, dikonversi ke UTC oleh InfluxDB
    - id_pemakaian tidak dimigrasikan
    """
    return (
        Point(MEASUREMENT)
        .tag("id_perangkat", str(id_perangkat))
        .tag("id_ruangan", str(id_ruangan))
        .tag("kode_ruangan", str(kode_ruangan))
        .tag("id_jenis", str(id_jenis))
        .field("energi_kwh", float(energi_kwh))
        .field("daya_watt", float(daya_watt))
        .time(waktu_wib.replace(tzinfo=WIB), WritePrecision.S)
    )


# ==========================================
# 3. AMBIL DATA DARI MYSQL
# ==========================================

QUERY_PEMAKAIAN = """
    SELECT
        p.waktu_catat,
        p.id_perangkat,
        pp.id_ruangan,
        r.kode_ruangan,
        r.id_jenis,
        p.energi_kwh,
        p.daya_watt
    FROM pemakaian p
    JOIN perangkat_pengukur pp
        ON pp.id_perangkat = p.id_perangkat
    JOIN ruangan r
        ON r.id_ruangan = pp.id_ruangan
    ORDER BY p.waktu_catat
"""


def ambil_data_mysql():
    """Mengembalikan (jumlah baris di tabel pemakaian, daftar baris hasil JOIN)."""
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT COUNT(*) AS n FROM pemakaian")
        jumlah_sumber = cur.fetchone()["n"]

        cur.execute(QUERY_PEMAKAIAN)
        baris = cur.fetchall()
        return jumlah_sumber, baris
    finally:
        conn.close()


# ==========================================
# 4. VALIDASI DAN PEMBUATAN POINT
# ==========================================

def siapkan_points(baris):
    """
    Mengembalikan (daftar point, jumlah dilewati, total energi).
    Berhenti dengan error jika ditemukan duplikat id_perangkat + waktu_catat.
    """
    points = []
    sudah_ada = set()
    dilewati = 0
    total_energi = 0.0

    for r in baris:
        # Validasi sesuai mapping: tidak boleh NULL atau negatif
        if (
            r["energi_kwh"] is None
            or r["daya_watt"] is None
            or r["energi_kwh"] < 0
            or r["daya_watt"] < 0
        ):
            dilewati += 1
            continue

        kunci = (r["id_perangkat"], r["waktu_catat"])
        if kunci in sudah_ada:
            raise RuntimeError(
                f"Duplikat id_perangkat dan waktu_catat: {kunci}. "
                "Perbaiki data sumber sebelum migrasi."
            )
        sudah_ada.add(kunci)

        points.append(buat_point(
            r["id_perangkat"],
            r["id_ruangan"],
            r["kode_ruangan"],
            r["id_jenis"],
            r["waktu_catat"],
            r["energi_kwh"],
            r["daya_watt"],
        ))
        total_energi += float(r["energi_kwh"])

    return points, dilewati, total_energi


# ==========================================
# 5. VERIFIKASI DI INFLUXDB
# ==========================================

def ambil_nilai(query_api, flux):
    for tabel in query_api.query(flux, org=INFLUX_ORG):
        for rekaman in tabel.records:
            return rekaman.get_value()
    return None


def verifikasi(client, jumlah_tertulis, total_tertulis):
    query_api = client.query_api()
    dasar = f'''
        from(bucket: "{INFLUX_BUCKET}")
          |> range(start: 1970-01-01T00:00:00Z)
          |> filter(fn: (r) => r._measurement == "{MEASUREMENT}"
                         and r._field == "energi_kwh"
                         and r.id_perangkat != "{DEMO_PERANGKAT}")
          |> group()
    '''
    jumlah_influx = ambil_nilai(query_api, dasar + "  |> count()")
    total_influx = ambil_nilai(query_api, dasar + "  |> sum()")

    print("\n--- VERIFIKASI ---")
    print(f"Jumlah titik : ditulis={jumlah_tertulis}  InfluxDB={jumlah_influx}")
    print(f"Total energi : ditulis={total_tertulis:.3f}  InfluxDB={total_influx:.3f}")

    if jumlah_influx == jumlah_tertulis and abs(total_influx - total_tertulis) < 0.001:
        print("Hasil: COCOK")
    else:
        print("Hasil: TIDAK COCOK, periksa data dan bucket.")


# ==========================================
# 6. PROGRAM UTAMA
# ==========================================

def main():
    jumlah_sumber, baris = ambil_data_mysql()
    print(f"Baris di tabel pemakaian: {jumlah_sumber}")

    points, dilewati, total_energi = siapkan_points(baris)

    with InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG) as client:
        write_api = client.write_api(write_options=SYNCHRONOUS)

        for i in range(0, len(points), BATCH_SIZE):
            write_api.write(
                bucket=INFLUX_BUCKET,
                org=INFLUX_ORG,
                record=points[i:i + BATCH_SIZE],
            )

        print(f"Titik ditulis : {len(points)}")
        print(f"Dilewati      : {dilewati}")

        verifikasi(client, len(points), total_energi)

    print("\nMIGRASI SELESAI")


if __name__ == "__main__":
    main()
