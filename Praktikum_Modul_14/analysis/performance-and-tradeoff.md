# Analisis Performa Query dan Trade-Off DBMS

Praktikum 14: Optimisasi Query, Transaksi, dan Evaluasi Jenis Basis Data (Praktik Basis Data, RPL24108)

| Komponen | Keterangan |
|---|---|
| Kelompok | Android |
| Proyek | Sistem Monitoring Penggunaan Energi Listrik Kampus |
| DBMS utama | MySQL 8.4.3, database `db_monitoring_listrik` (seluruh tabel InnoDB) |
| DBMS tambahan | InfluxDB v2.10.1 (Time Series Database), bucket `monitoring_listrik` |
| Data uji | Tabel `pemakaian_uji`, 100.007 baris (7 baris asli + 100.000 baris data uji) |

Dokumen ini terdiri dari dua bagian: [analisis performa query](#1-analisis-performa-query) (perbandingan sebelum dan sesudah optimisasi) dan [analisis trade-off DBMS tambahan](#2-analisis-trade-off-dbms-tambahan-influxdb).

---

## 1. Analisis Performa Query

### 1.1 Kebutuhan query

Rekap total pemakaian energi tiap ruangan pada 1 sampai 7 Oktober 2026. Kebutuhan ini memakai WHERE (periode), JOIN (empat tabel), dan agregasi (`COUNT` dan `SUM`) sekaligus. Query dijalankan pada `pemakaian_uji`, salinan tabel `pemakaian` yang sengaja hanya memiliki primary key, supaya kondisi sebelum optimisasi tidak terbantu indeks lain. Tabel asli tidak diubah.

### 1.2 Query awal dan hasil EXPLAIN

Query awal (`mysql/query/query-before.sql`):

```sql
SELECT
    r.kode_ruangan,
    r.nama_ruangan,
    jr.nama_jenis,
    COUNT(*) AS jumlah_pencatatan,
    SUM(p.energi_kwh) AS total_kwh
FROM pemakaian_uji p
JOIN perangkat_pengukur pp ON p.id_perangkat = pp.id_perangkat
JOIN ruangan r ON pp.id_ruangan = r.id_ruangan
JOIN jenis_ruangan jr ON r.id_jenis = jr.id_jenis
WHERE DATE(p.waktu_catat) BETWEEN '2026-10-01' AND '2026-10-07'
GROUP BY r.id_ruangan, r.kode_ruangan, r.nama_ruangan, jr.nama_jenis
ORDER BY total_kwh DESC;
```

Query menghasilkan 4 baris (satu per ruangan):

| kode_ruangan | nama_ruangan | nama_jenis | jumlah_pencatatan | total_kwh |
|---|---|---|---:|---:|
| LAB-RPL | Laboratorium RPL | Laboratorium | 2018 | 6557.400 |
| RD-01 | Ruang Dosen 01 | Ruang Dosen | 1009 | 3289.740 |
| RK-101 | Ruang Kelas 101 | Ruang Kelas | 1011 | 3267.200 |
| RK-102 | Ruang Kelas 102 | Ruang Kelas | 1009 | 3260.560 |

Hasil `EXPLAIN` pada query awal (sebelum indeks dibuat), diurutkan sesuai urutan pemrosesan optimizer:

| Tabel | type | possible_keys | key | rows | filtered | Extra |
|---|---|---|---|---:|---:|---|
| jr | index | PRIMARY | uq_jenis_nama | 3 | 100.00 | Using index; Using temporary; Using filesort |
| r | ref | PRIMARY, fk_ruangan_jenis | fk_ruangan_jenis | 1 | 100.00 | |
| pp | ref | PRIMARY, fk_perangkat_ruangan | fk_perangkat_ruangan | 1 | 100.00 | Using index |
| **p** | **ALL** | NULL | NULL | **96735** | 10.00 | Using where; Using join buffer (hash join) |

Tiga tabel kecil (`jr`, `r`, `pp`) sudah memakai indeks dengan baik. Masalah ada pada `pemakaian_uji` (alias `p`): dibaca seluruhnya tanpa indeks, dan sekitar 90% baris yang dibaca dibuang oleh kondisi WHERE. `Using temporary` dan `Using filesort` muncul karena `GROUP BY` dan `ORDER BY`, yang wajar pada query rekap.

### 1.3 Permasalahan yang ditemukan

`EXPLAIN ANALYZE` memperlihatkan `Table scan on p` membaca seluruh 100.007 baris, lalu kondisi tanggal baru diterapkan pada tahap `Filter`. Penyebabnya ada dua:

1. Tidak ada indeks pada kolom `waktu_catat`.
2. Kondisi `DATE(p.waktu_catat)` membungkus kolom dengan fungsi, sehingga indeks (kalau ada) tidak bisa dipakai untuk mencari rentang tanggal.

### 1.4 Strategi optimisasi

**Langkah 1: tulis ulang WHERE sebagai rentang langsung pada kolom** (`mysql/query/query-after.sql`). Batas atas `< '2026-10-08'` dipilih supaya seluruh hari 7 Oktober tetap terhitung, sama seperti `BETWEEN ... '2026-10-07'` pada query awal.

```sql
SELECT
    r.kode_ruangan,
    r.nama_ruangan,
    jr.nama_jenis,
    COUNT(*) AS jumlah_pencatatan,
    SUM(p.energi_kwh) AS total_kwh
FROM pemakaian_uji p
JOIN perangkat_pengukur pp ON p.id_perangkat = pp.id_perangkat
JOIN ruangan r ON pp.id_ruangan = r.id_ruangan
JOIN jenis_ruangan jr ON r.id_jenis = jr.id_jenis
WHERE p.waktu_catat >= '2026-10-01'
  AND p.waktu_catat <  '2026-10-08'
GROUP BY r.id_ruangan, r.kode_ruangan, r.nama_ruangan, jr.nama_jenis
ORDER BY total_kwh DESC;
```

**Langkah 2: buat indeks komposit** (`mysql/index/index-optimization.sql`).

```sql
USE db_monitoring_listrik;

CREATE INDEX idx_pemuji_waktu_perangkat
ON pemakaian_uji (waktu_catat, id_perangkat, energi_kwh);

ANALYZE TABLE pemakaian_uji;

SHOW INDEX FROM pemakaian_uji;
```

Urutan kolom indeks:

- `waktu_catat` paling depan karena dipakai untuk pencarian rentang.
- `id_perangkat` berikutnya karena dipakai untuk JOIN.
- `energi_kwh` ikut dimasukkan supaya `SUM` bisa dihitung langsung dari indeks tanpa membuka baris tabel (covering index).

Kolom yang diambil query awal sudah hanya yang dibutuhkan (tidak ada `SELECT *`), jadi tidak ada kolom yang perlu dibuang. Hasil query setelah optimisasi tetap 4 baris dengan nilai yang sama.

### 1.5 Perbandingan sebelum dan sesudah optimisasi

| Indikator | Sebelum | Sesudah |
|---|---|---|
| Query | `WHERE DATE(waktu_catat) BETWEEN ...`, tanpa indeks | `WHERE waktu_catat >= ... AND waktu_catat < ...`, dengan indeks komposit `idx_pemuji_waktu_perangkat` |
| Access type | ALL | range |
| Indeks digunakan | Tidak ada (possible_keys NULL, key NULL) | `idx_pemuji_waktu_perangkat` |
| Estimasi rows | 96.735 | 5.047 |
| Extra | Using where; Using join buffer (hash join) | Using where; Using index; Using join buffer (hash join) |
| Waktu aktual (`EXPLAIN ANALYZE`, 3 percobaan) | 315,516 ms, 210,444 ms, 205,188 ms (stabil sekitar 205 sampai 210 ms) | 14,3 ms, 7,11 ms, 8,16 ms (stabil sekitar 7 sampai 8 ms) |
| Ukuran indeks tambahan | Tidak ada indeks sekunder (hanya PRIMARY) | 3,52 MB (data 5,52 MB) |

Waktu aktual diambil dari angka kedua pada `actual time` di baris paling atas (`Sort: total_kwh DESC`). Percobaan pertama lebih lambat pada kedua kondisi karena data belum ada di cache, jadi perbandingan memakai dua percobaan terakhir: rata-rata **207,8 ms menjadi 7,6 ms**, sekitar 27 kali lebih cepat.

Pada rencana eksekusi, `Table scan on p` sebelumnya memakan sekitar 77 ms dan filter `DATE()` menambah sekitar 100 ms. Setelah optimisasi, pemindaian indeks hanya sekitar 1 sampai 2 ms (rows=5047 pada ketiga percobaan, sama dengan estimasi).

### 1.6 Eksperimen: dampak WHERE dan indeks

Empat kombinasi diuji untuk memisahkan pengaruh penulisan WHERE dari pengaruh indeks:

| No | Kondisi WHERE | Indeks | type | rows (estimasi) |
|---|---|---|---|---:|
| 1 | `DATE()` | tidak ada | ALL | 96.735 |
| 2 | Rentang | tidak ada | ALL | 100.082 |
| 3 | Rentang | ada | range | 5.047 |
| 4 | `DATE()` | ada | index | 100.082 |

Dua perubahan saling melengkapi. Menulis ulang WHERE saja tidak mengubah apa pun selama indeksnya belum ada (kondisi 2). Sebaliknya, indeks saja tidak cukup kalau kondisi tetap memakai `DATE()`, karena MySQL hanya memindai seluruh indeks (kondisi 4). Hasil baru berubah kalau keduanya dilakukan (kondisi 3).

### 1.7 Biaya optimisasi

Optimisasi ini tidak gratis:

- **Ruang penyimpanan.** Indeks berukuran 3,52 MB, sekitar 64% dari ukuran data tabel (5,52 MB).
- **Pekerjaan tulis.** Setiap `INSERT` ke tabel harus ikut memperbarui indeks. Tabel pemakaian menerima pencatatan terus-menerus dari perangkat pengukur, jadi biaya ini perlu diperhitungkan.
- **Waktu pembuatan.** Indeks selesai dibuat dalam 0,3489 detik pada 100.007 baris.

### 1.8 Kesimpulan

Pada query rekap pemakaian, rencana eksekusi awal membaca seluruh isi tabel (type ALL, estimasi 96.735 baris) karena tidak ada indeks pada `waktu_catat` dan kondisi WHERE memakai fungsi `DATE()`. Setelah kondisi ditulis sebagai rentang dan dibuat indeks komposit, MySQL memakai range scan dengan estimasi 5.047 baris, dan waktu aktual berubah dari sekitar 207,8 ms menjadi sekitar 7,6 ms. Hasil query tetap sama.

Kesimpulan ini tidak hanya bertumpu pada penurunan estimasi `rows`, tetapi juga pada waktu aktual dari tiga kali `EXPLAIN ANALYZE`. Nilai `rows` hanya estimasi dan berubah antarpengukuran (96.735 pada `EXPLAIN` awal dan 100.082 pada pengukuran lain, padahal isi tabel 100.007 baris).

Angka berasal dari data uji buatan sendiri (100.007 baris) pada satu komputer dan dipengaruhi cache serta kondisi sistem, sehingga tidak bisa dianggap angka mutlak.

---

## 2. Analisis Trade-Off DBMS Tambahan (InfluxDB)

### 2.1 Workload yang ditangani

Data pemakaian listrik dari perangkat pengukur (tabel `pemakaian`). Data ditulis terus-menerus (append-only), hampir tidak pernah diubah atau dihapus per baris, dan dibaca per rentang waktu: grafik konsumsi, total kWh per ruangan per periode, serta perbandingan dengan batas pemakaian.

Sebagai gambaran skala, 50 perangkat yang mencatat setiap 1 menit menghasilkan 72.000 baris per hari, atau sekitar 26 juta baris per tahun. Bentuk ini cocok dengan jenis Time Series Database, yang contoh workload-nya adalah sensor, GPS, dan monitoring.

Pada Pertemuan 13, tabel `pemakaian` dimigrasikan ke measurement `pemakaian_listrik` di bucket `monitoring_listrik` (7 dari 7 titik data tertulis, 0 dilewati). `waktu_catat` menjadi timestamp, `id_perangkat`, `id_ruangan`, `kode_ruangan`, dan `id_jenis` menjadi tag, sedangkan `energi_kwh` dan `daya_watt` menjadi field.

### 2.2 Perbandingan dengan MySQL pada kebutuhan yang mirip

Tiga query Flux yang diuji di Pertemuan 13 mewakili workload di atas:

| Query | Fungsi | Hasil (data RK-101) |
|---|---|---|
| Query 1 | Data satu ruangan pada rentang waktu | Tiga titik data: 1.85, 2.10, dan 3.25 kWh |
| Query 2 | Total kWh per ruangan per hari | 3.95 kWh (1 Oktober) dan 3.25 kWh (5 Oktober) |
| Query 3 | Total kWh per ruangan beserta `id_jenis` | 7.20 kWh untuk RK-101 (`id_jenis` 1) |

Kebutuhan serupa (rekap total kWh per ruangan pada rentang tanggal) sudah dikerjakan di MySQL pada bagian 1 dokumen ini:

| Aspek | MySQL (bagian 1) | InfluxDB (Pertemuan 13) |
|---|---|---|
| Cara query | JOIN empat tabel, WHERE rentang waktu, GROUP BY ruangan | Filter dan group pada satu measurement, dengan `aggregateWindow` untuk total per hari. `kode_ruangan` dan `id_jenis` sudah menjadi tag, jadi tidak perlu JOIN |
| Yang perlu disiapkan | Indeks komposit (`waktu_catat`, `id_perangkat`, `energi_kwh`). Tanpa indeks, query membaca seluruh tabel | Rentang waktu menjadi cara akses utama, dan tag diindeks untuk filter |
| Hasil yang diukur | Data uji 100.007 baris: sekitar 208 ms tanpa indeks, sekitar 7,6 ms dengan indeks | Diuji pada 7 titik data, jadi waktunya tidak dibandingkan |
| Biaya penyimpanan | Indeks 3,52 MB di samping data 5,52 MB, dan indeks ikut diperbarui setiap ada data baru | Kompresi deret waktu dan retention policy mengatur pertumbuhan data (belum diukur) |

Perbandingan waktu antara kedua DBMS tidak dibuat karena InfluxDB hanya diuji pada 7 titik data, dan modul tidak mewajibkan benchmark.

### 2.3 Kelebihan InfluxDB untuk kebutuhan proyek ini

| Kelebihan | Penjelasan dan bukti |
|---|---|
| Bentuk data pas | Waktu menjadi kunci data, nilai ukur (`energi_kwh`, `daya_watt`) menjadi field, dan identitas perangkat serta ruangan menjadi tag. |
| Query rentang waktu lebih ringkas | Total per hari dan total per ruangan cukup ditulis pada satu measurement tanpa JOIN. |
| Pertumbuhan data bisa diatur | Data mentah disimpan menurut retention policy (usulan 90 hari), lalu diringkas per jam atau per hari di bucket terpisah. Ini masih usulan dan belum diuji. |
| Penulisan dan penyimpanan efisien | Penulisan berurutan waktu cepat dan data deret waktu dikompresi. Ini alasan pemilihan DBMS dan belum diukur di praktikum. |

### 2.4 Keterbatasan InfluxDB dibandingkan MySQL

| Keterbatasan | Penjelasan dan bukti |
|---|---|
| Tidak ada foreign key, tidak bisa JOIN ke MySQL | Hubungan ke perangkat dan ruangan dijaga lewat tag, script migrasi, dan aplikasi. |
| Tidak ada UPDATE seperti SQL | Nilai diubah dengan menulis ulang titik data yang sama. Di praktikum, `energi_kwh` berubah dari 1.5 menjadi 2.5. |
| Delete tidak per baris | Penghapusan memakai rentang waktu dan predicate tag, tidak bisa berdasarkan nilai field. |
| Tipe field dan tag terbatas | Tipe field terkunci pada penulisan pertama, dan tag sebaiknya berkardinalitas rendah. |
| Data ringkasan tidak bisa dikembalikan | Data yang sudah di-downsample tidak bisa kembali ke resolusi aslinya. |
| Dua sistem harus dikelola | Ada dua database yang dicadangkan dan dijaga konsistensinya, dan laporan gabungan harus dirancang di level aplikasi. |

### 2.5 Data yang tetap dikelola MySQL

| Tabel | Baris | Alasan tetap di MySQL |
|---|---:|---|
| `pengguna` | 3 | Akun dan peran. Password disimpan sebagai hash dan hanya butuh operasi CRUD biasa. |
| `jenis_ruangan` | 3 | Data master kecil yang berelasi lewat foreign key. |
| `ruangan` | 4 | Data master yang punya `kode_ruangan` unik dan foreign key ke `jenis_ruangan`. |
| `perangkat_pengukur` | 5 | Data master perangkat (status aktif, nonaktif, rusak) dan acuan keabsahan `id_perangkat`. Berelasi ke `ruangan`. |
| `batas_pemakaian` | 4 | Aturan batas kWh per jenis ruangan dan periode. Berelasi ke `jenis_ruangan` dan jarang berubah. |
| `peringatan` | 3 | Status notifikasi sering diubah (menunggu, terkirim, dibaca, gagal) dan berelasi ke `ruangan` dan `batas_pemakaian`. Skenario transaksi di Aktivitas 4 juga memakai data peringatan. |

### 2.6 Keputusan arsitektur kelompok

| No | Keputusan | Alasan |
|---:|---|---|
| 1 | Hanya data pemakaian yang ditangani InfluxDB | Satu-satunya data yang tumbuh cepat, bersifat append-only, dan dibaca per waktu. |
| 2 | MySQL menjadi sumber kebenaran untuk data master, akun, aturan batas, dan peringatan | Data ini butuh foreign key, UPDATE, dan transaksi. |
| 3 | `id_perangkat`, `id_ruangan`, `kode_ruangan`, dan `id_jenis` disalin ke InfluxDB sebagai tag | Tidak ada JOIN lintas DBMS, jadi tag menjadi penghubung. Detail lain tetap dicari di MySQL. |
| 4 | Aplikasi dan script menjembatani kedua sistem | Konsistensi data dan laporan gabungan dijaga di level aplikasi. |
| 5 | Data mentah mengikuti retention policy (usulan 90 hari) dan diringkas per jam atau per hari | Mengendalikan pertumbuhan data. |

Alur data yang dirancang:

1. Perangkat pengukur mengirim pembacaan energi.
2. Script atau aplikasi memeriksa `id_perangkat` ke MySQL (`perangkat_pengukur`), lalu menulis titik data ke InfluxDB lengkap dengan tag-nya.
3. Grafik dan total kWh per periode dibaca dari InfluxDB.
4. Aplikasi membandingkan hasil agregasi dengan `batas_pemakaian` di MySQL, memakai `id_jenis` dari tag.
5. Kalau melewati batas, aplikasi mencatat baris peringatan baru di MySQL, dan statusnya diperbarui di sana.

### 2.7 Hal yang perlu diingat

Migrasi ke InfluxDB baru diuji pada 7 data. Kelebihan InfluxDB pada data besar belum diukur langsung, dan modul memang tidak mewajibkan benchmark tujuh jenis DBMS.
