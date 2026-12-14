import mysql.connector
from datetime import timezone, timedelta
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

WIB = timezone(timedelta(hours=7))
BUCKET = "monitoring_listrik"

QUERY_EKSTRAKSI = """
SELECT p.waktu_catat, p.id_perangkat, pp.id_ruangan,
       r.kode_ruangan, r.id_jenis, p.energi_kwh, p.daya_watt
FROM pemakaian p
JOIN perangkat_pengukur pp ON pp.id_perangkat = p.id_perangkat
JOIN ruangan r ON r.id_ruangan = pp.id_ruangan
ORDER BY p.waktu_catat
"""

db = mysql.connector.connect(host="localhost", user="sdg_admin",
        password="A12345", database="db_monitoring_listrik")
cur = db.cursor(dictionary=True)
cur.execute(QUERY_EKSTRAKSI)

client = InfluxDBClient(url="http://localhost:8086",
        token="YXCZDgtKpy_PjvkOnaOApPhxtNxHGDkvnlChKvB5YIudHULuvRLnu3nc9a-G2WU-okV2NPdVkgdN2whyE5rKpw==", org="kampus")
write_api = client.write_api(write_options=SYNCHRONOUS)

batch, total, dilewati = [], 0, 0
for r in cur:
    if r["energi_kwh"] is None or r["daya_watt"] is None:
        dilewati += 1      # baris tidak valid dilewati
        continue
    batch.append(
        Point("pemakaian_listrik")
        .tag("id_perangkat", str(r["id_perangkat"]))
        .tag("id_ruangan", str(r["id_ruangan"]))
        .tag("kode_ruangan", r["kode_ruangan"])
        .tag("id_jenis", str(r["id_jenis"]))
        .field("energi_kwh", float(r["energi_kwh"]))
        .field("daya_watt", float(r["daya_watt"]))
        .time(r["waktu_catat"].replace(tzinfo=WIB), WritePrecision.S)
    )
    if len(batch) == 5000:
        write_api.write(bucket=BUCKET, record=batch)
        total += len(batch)
        batch = []
if batch:
    write_api.write(bucket=BUCKET, record=batch)
    total += len(batch)

print("Berhasil ditulis:", total, "| dilewati:", dilewati)
client.close()
db.close()
