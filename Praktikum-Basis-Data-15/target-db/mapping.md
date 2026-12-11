# Mapping Migrasi: MySQL (db_monitoring_listrik) ke InfluxDB

Dokumen ini menjelaskan bagaimana tabel `pemakaian` di MySQL diterjemahkan ke bentuk data di InfluxDB. InfluxDB tidak memiliki `CREATE TABLE`, jadi dokumen ini berfungsi sebagai pengganti skema. Aturan di sini diimplementasikan di `pemetaan.py`, yang dipakai oleh `migrasi.py`, `create.py`, dan `update.py`.

## 1. Ringkasan

| Aspek | Keputusan |
|---|---|
| DBMS sumber | MySQL 8.0, database `db_monitoring_listrik` |
| DBMS tujuan | InfluxDB 2.7 |
| Tabel yang dimigrasikan | `pemakaian` (7 baris) |
| Organisasi | `kampus` |
| Bucket | `monitoring_listrik` |
| Measurement | `pemakaian_listrik` |
| Timestamp | `waktu_catat`, dianggap WIB lalu dikonversi ke UTC |
| Tabel yang tetap di MySQL | `pengguna`, `jenis_ruangan`, `ruangan`, `perangkat_pengukur`, `batas_pemakaian`, `peringatan` |
| Tabel yang tidak dimigrasikan | `pemakaian_uji` (data uji performa, 100.008 baris), `peringatan_uji` (data uji coba), `tes_satu_index`, `tes_dua_index` |

## 2. Pemetaan Kolom

| Kolom MySQL | Tipe di MySQL | Peran di InfluxDB | Tipe di InfluxDB | Aturan / transformasi |
|---|---|---|---|---|
| `waktu_catat` | datetime | timestamp (`_time`) | - | Dianggap WIB (UTC+7), dikonversi ke UTC, presisi detik |
| `id_perangkat` | int | tag `id_perangkat` | string | Diubah ke string, nilainya sama dengan di MySQL |
| `id_ruangan` | int (lewat JOIN `perangkat_pengukur`) | tag `id_ruangan` | string | Disalin saat ekstraksi karena InfluxDB tidak bisa JOIN ke MySQL |
| `kode_ruangan` | varchar (lewat JOIN `ruangan`) | tag `kode_ruangan` | string | Disalin agar bisa difilter tanpa lookup |
| `id_jenis` | int (lewat JOIN `ruangan`) | tag `id_jenis` | string | Disalin agar hasil agregasi bisa dibandingkan dengan `batas_pemakaian` |
| `energi_kwh` | decimal(10,3) | field `energi_kwh` | float | Cast ke float, tidak boleh NULL atau negatif |
| `daya_watt` | decimal(10,2) | field `daya_watt` | float | Cast ke float, tidak boleh NULL atau negatif |
| `id_pemakaian` | bigint | tidak dimigrasikan | - | Digantikan kombinasi measurement + tag + timestamp |

## 3. Aturan Kunci

**Keunikan titik data.** Di InfluxDB, titik data diidentifikasi oleh kombinasi measurement, tag, dan timestamp. Migrasi mengasumsikan kombinasi `id_perangkat` dan `waktu_catat` unik. Jika ditemukan duplikat, skrip berhenti dengan pesan error dan data sumber harus diperbaiki dulu. Tabel `pemakaian` saat ini tidak memiliki duplikat.

**Validasi.** Baris dengan `energi_kwh` atau `daya_watt` bernilai NULL atau negatif dilewati dan dihitung di hasil migrasi.

**Pembaruan dilakukan dengan menulis ulang titik.** Tidak ada perintah `UPDATE` seperti di SQL. Menulis titik dengan measurement, tag, dan timestamp yang sama akan menimpa nilai field.

**Penghapusan dilakukan berdasarkan rentang waktu dan predicate tag.** Tidak ada penghapusan per baris berdasarkan `id_pemakaian`.

**Migrasi tidak menghapus data.** Karena titik diidentifikasi oleh measurement, tag, dan timestamp, menjalankan ulang migrasi hanya menimpa titik yang sama dan tidak menambah duplikat.

**Sumber id_ruangan dan kode_ruangan.** Nilai ini diambil dari MySQL saat ekstraksi, melalui JOIN `pemakaian` ke `perangkat_pengukur`, lalu ke `ruangan`.

## 4. Contoh Lookup Tag

Nilai tag diambil dari tabel referensi MySQL saat migrasi:

| `id_perangkat` | `id_ruangan` | `kode_ruangan` | `id_jenis` |
|---|---|---|---|
| 1 | 3 | LAB-RPL | 2 |
| 2 | 2 | RK-102 | 1 |
| 3 | 3 | LAB-RPL | 2 |
| 4 | 3 | LAB-RPL | 2 |
| 5 | 4 | RD-01 | 3 |

## 5. Contoh Transformasi Satu Baris

Baris MySQL:

```
id_pemakaian=1, id_perangkat=1, waktu_catat='2026-10-01 08:00:00', energi_kwh=1.850, daya_watt=1850.00
```

Hasil di InfluxDB (dalam bentuk line protocol, dengan timestamp dikonversi ke UTC):

```
pemakaian_listrik,id_perangkat=1,id_ruangan=3,kode_ruangan=LAB-RPL,id_jenis=2 energi_kwh=1.85,daya_watt=1850.0 <timestamp 2026-10-01 01:00:00 UTC>
```

`id_pemakaian` tidak ikut ditulis.

## 6. Data Demo CRUD

Data demo dipakai untuk mendemonstrasikan operasi CRUD tanpa mengubah data asli.

| Atribut | Nilai |
|---|---|
| `id_perangkat` | `999` (tidak ada di `perangkat_pengukur`) |
| `id_ruangan` | `999` |
| `kode_ruangan` | `DEMO-CRUD` |
| `id_jenis` | `999` |
| Waktu | 2026-12-07 10:00 WIB |
| Nilai awal (create) | energi 2,5 kWh, daya 2500 watt |
| Nilai setelah update | energi 3,5 kWh, daya 3500 watt |

Operasi dan skripnya:

| Operasi | Skrip | Keterangan |
|---|---|---|
| CREATE | `create.py` | Menulis titik demo |
| READ (SELECT) | `read.py` | Menampilkan seluruh titik dalam bentuk tabel |
| UPDATE | `update.py` | Menulis ulang titik demo dengan nilai baru, nilai lama tertimpa |
| DELETE | `delete.py` | Menghapus titik demo saja, dibatasi pada `id_perangkat = 999` dan 7 Desember 2026 WIB |

## 7. Alur Migrasi

1. Ekstraksi tabel `pemakaian` dengan JOIN ke `perangkat_pengukur` dan `ruangan`.
2. Validasi: membuang baris NULL atau negatif, dan berhenti jika ada duplikat `id_perangkat` + `waktu_catat`.
3. Transformasi: konversi WIB ke UTC, konversi decimal ke float, dan pemetaan kolom menjadi tag atau field sesuai `pemetaan.py`.
4. Penulisan ke InfluxDB dalam batch 5.000 titik.
5. Verifikasi: jumlah titik dan total `energi_kwh` di InfluxDB dibandingkan dengan yang ditulis.

## 8. Kebijakan Retensi

Data mentah disimpan 90 hari. Ringkasan per jam atau per hari disimpan lebih lama. Kebijakan ini diatur melalui retention policy di bucket dan belum diterapkan pada skrip.

## 9. Hasil Verifikasi

Diisi setelah migrasi dijalankan.

| Pemeriksaan | Nilai di MySQL | Nilai di InfluxDB | Keterangan |
|---|---|---|---|
| Jumlah titik | 7 | | |
| Total energi_kwh | | | |

## 10. Query Verifikasi di InfluxDB

Query lengkap tersimpan di `query_influx.flux`. Ringkasannya:

| Tujuan | Keterangan |
|---|---|
| Jumlah data migrasi | `count()` pada `energi_kwh`, tidak termasuk id 999. Harus 7. |
| Total energi migrasi | `sum()` pada `energi_kwh`, tidak termasuk id 999. Dibandingkan dengan `SUM(energi_kwh)` di MySQL. |
| Seluruh data migrasi | Tabel lengkap untuk screenshot bukti migrasi. |
| Hasil CRUD | Hanya titik demo id 999 pada 7 Desember 2026 WIB. Setelah delete, hasilnya kosong. |
