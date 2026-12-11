"""
UPDATE: mengubah nilai titik demo.

Di InfluxDB tidak ada perintah UPDATE. Pembaruan dilakukan dengan menulis
ulang titik yang measurement, tag, dan timestamp-nya sama, sehingga nilai
lama tertimpa. Jalankan create_satu_file.py dulu.

PERINGATAN: token InfluxDB ditulis langsung di kode. Jangan di-push ke
repository GitHub yang publik.

Cara menjalankan:
    pip install influxdb-client
    python update_satu_file.py
"""

from datetime import datetime, timezone, timedelta

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS


# ==========================================
# KONFIGURASI
# ==========================================

WIB = timezone(timedelta(hours=7))

INFLUX_URL = "http://localhost:8086"
INFLUX_TOKEN = "eMHQoN2XVSzHqCqhWvPE0MZr8OwW64dxdbRI_3dHnlbERzLk77tW2G2KlLHRDgvi3i_WX-dWTIjSqXQJX-njKg=="
INFLUX_ORG = "kampus"
INFLUX_BUCKET = "monitoring_listrik"

MEASUREMENT = "pemakaian_listrik"


# ==========================================
# DATA DEMO (identitas harus sama dengan create)
# ==========================================

def buat_point_demo(energi_kwh, daya_watt):
    return (
        Point(MEASUREMENT)
        .tag("id_perangkat", "999")
        .tag("id_ruangan", "999")
        .tag("kode_ruangan", "DEMO-CRUD")
        .tag("id_jenis", "999")
        .field("energi_kwh", float(energi_kwh))
        .field("daya_watt", float(daya_watt))
        .time(datetime(2026, 12, 7, 10, 0, 0, tzinfo=WIB), WritePrecision.S)
    )


# ==========================================
# PROGRAM UTAMA
# ==========================================

def main():
    with InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG) as client:
        write_api = client.write_api(write_options=SYNCHRONOUS)
        write_api.write(
            bucket=INFLUX_BUCKET,
            org=INFLUX_ORG,
            record=buat_point_demo(energi_kwh=3.5, daya_watt=3500.0),
        )

    print("UPDATE BERHASIL")
    print("Energi diperbarui menjadi 3.5 kWh, daya menjadi 3500 watt.")


if __name__ == "__main__":
    main()
