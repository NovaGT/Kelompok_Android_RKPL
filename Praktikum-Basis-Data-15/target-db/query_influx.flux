// ==========================================================
// Query verifikasi untuk bucket monitoring_listrik
// Salin satu blok ke Data Explorer InfluxDB lalu klik Submit.
// ==========================================================


// ----------------------------------------------------------
// 1. JUMLAH DATA HASIL MIGRASI (tidak termasuk data demo CRUD)
//    Harus sama dengan jumlah baris tabel pemakaian di MySQL, yaitu 7.
// ----------------------------------------------------------
from(bucket: "monitoring_listrik")
  |> range(start: 1970-01-01T00:00:00Z)
  |> filter(fn: (r) => r._measurement == "pemakaian_listrik")
  |> filter(fn: (r) => r._field == "energi_kwh")
  |> filter(fn: (r) => r.id_perangkat != "999")
  |> group()
  |> count()


// ----------------------------------------------------------
// 2. TOTAL ENERGI HASIL MIGRASI (tidak termasuk data demo CRUD)
//    Dibandingkan dengan SUM(energi_kwh) di MySQL.
// ----------------------------------------------------------
from(bucket: "monitoring_listrik")
  |> range(start: 1970-01-01T00:00:00Z)
  |> filter(fn: (r) => r._measurement == "pemakaian_listrik")
  |> filter(fn: (r) => r._field == "energi_kwh")
  |> filter(fn: (r) => r.id_perangkat != "999")
  |> group()
  |> sum()


// ----------------------------------------------------------
// 3. SEMUA DATA HASIL MIGRASI DALAM BENTUK TABEL
//    Untuk screenshot bukti migrasi.
// ----------------------------------------------------------
from(bucket: "monitoring_listrik")
  |> range(start: 1970-01-01T00:00:00Z)
  |> filter(fn: (r) => r._measurement == "pemakaian_listrik")
  |> filter(fn: (r) => r.id_perangkat != "999")
  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
  |> sort(columns: ["_time"])


// ----------------------------------------------------------
// 4. READ (SELECT) HASIL CRUD: hanya titik demo id_perangkat 999
//    Jalankan setelah create.py, setelah update.py, dan setelah delete.py.
//    Setelah delete.py, hasilnya harus kosong.
//    Rentang 7 Desember 2026 WIB = 2026-12-06 17:00 UTC sampai 2026-12-07 17:00 UTC.
// ----------------------------------------------------------
from(bucket: "monitoring_listrik")
  |> range(start: 2026-12-06T17:00:00Z, stop: 2026-12-07T17:00:00Z)
  |> filter(fn: (r) => r._measurement == "pemakaian_listrik")
  |> filter(fn: (r) => r.id_perangkat == "999")
  |> pivot(rowKey: ["_time"], columnKey: ["_field"], valueColumn: "_value")
  |> sort(columns: ["_time"])
