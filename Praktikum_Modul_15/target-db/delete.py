"""
DELETE: menghapus titik demo saja (id_perangkat 999 pada 7 Desember 2026 WIB).

Data migrasi tidak ikut terhapus karena predicate hanya mengenai id_perangkat 999.

PERINGATAN: token InfluxDB ditulis langsung di kode. Jangan di-push ke
repository GitHub yang publik.

Cara menjalankan:
    pip install influxdb-client
    python delete_satu_file.py
"""

from datetime import datetime, timezone, timedelta

from influxdb_client import InfluxDBClient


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
# PROGRAM UTAMA
# ==========================================

def main():
    # Rentang 7 Desember 2026 WIB, dikonversi ke UTC
    mulai = datetime(2026, 12, 7, tzinfo=WIB).astimezone(timezone.utc)
    selesai = datetime(2026, 12, 8, tzinfo=WIB).astimezone(timezone.utc)

    predicate = f'_measurement="{MEASUREMENT}" AND id_perangkat="999"'

    with InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG) as client:
        client.delete_api().delete(
            start=mulai,
            stop=selesai,
            predicate=predicate,
            bucket=INFLUX_BUCKET,
            org=INFLUX_ORG,
        )

    print("DELETE BERHASIL")
    print("Titik demo (id_perangkat 999) dihapus. Data migrasi tidak tersentuh.")


if __name__ == "__main__":
    main()
