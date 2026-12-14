# Praktikum Basis Data: Kelompok Android (Modul 15)

Repository ini berisi proyek perancangan basis data untuk **Sistem Monitoring Penggunaan Energi Listrik Kampus**. Data pemakaian listrik disimpan di MySQL/MariaDB sebagai sumber, lalu tabel pemakaian dimigrasikan ke InfluxDB sebagai DBMS tujuan.

## Anggota Kelompok

| NIM | Nama |
|---|---|
| 264311066 | Dwi Riski Nugroho |
| 264311080 | Nova |
| 264311082 | R. Nabil Wijaya Pratama |

## Ringkasan Proyek

| Aspek | Keterangan |
|---|---|
| Objek | Sistem Monitoring Penggunaan Energi Listrik Kampus |
| DBMS sumber | MySQL 8.4.3, database `db_monitoring_listrik` |
| DBMS tujuan | InfluxDB v2.10.1, bucket `monitoring_listrik` |
| Data yang dimigrasikan | Tabel `pemakaian` (7 baris) |
| Data yang tetap di MySQL | `pengguna`, `jenis_ruangan`, `ruangan`, `perangkat_pengukur`, `batas_pemakaian`, `peringatan` |

Proses bisnis yang diangkat:

1. **Pencatatan pemakaian energi.** Perangkat pengukur mencatat pemakaian per ruangan. Data ini dimigrasikan ke InfluxDB karena bersifat append-only dan dibaca per rentang waktu.
2. **Pemantauan batas dan peringatan.** Pemakaian dibandingkan dengan batas, lalu peringatan dicatat. Data ini tetap di MySQL karena membutuhkan foreign key, pembaruan status, dan transaksi.
3. **Pengelolaan data master dan akun.** Admin mengelola jenis ruangan, ruangan, perangkat, dan akun pengguna. Data ini tetap di MySQL.

## Struktur Repository

```
Kelompok_Android_RKPL/
├── README.md              # Ringkasan proyek dan panduan menjalankan
├── design/
│   └── erd_mysql.md       # ERD database MySQL (diagram Mermaid)
├── mysql/
│   └── db_monitoring_listrik.sql   # Ekspor DDL dan data uji MySQL
├── target-db/             # Migrasi dan CRUD ke InfluxDB
│   ├── mapping.md         # Pemetaan MySQL ke InfluxDB (pengganti skema)
│   ├── query_influx.flux  # Query verifikasi di Data Explorer
│   ├── migrasi.py         # Migrasi dengan config.py dan pemetaan.py
│   ├── create.py
│   ├── update.py
│   ├── delete.py
├── evidence/              # Screenshot bukti unjuk kerja CRUD
└── docs/
    ├── lembar_kerja_modul_15.md   # Lembar kerja praktikum yang sudah diisi

```

## Cara Menjalankan

### 1. Siapkan MySQL

Nyalakan laragon/XAMPP
Import file ekspor ke MySQL:

```
```

File ini juga berisi tabel uji (`pemakaian_uji`, `peringatan_uji`, `tes_satu_index`, `tes_dua_index`) yang tidak ikut dimigrasikan.

### 2. Siapkan InfluxDB
nyalakan influxdb(di kelompok kami, kami menyalakan influxdb melalui docker)

Buat bucket `monitoring_listrik` dan organisasi `kampus` di InfluxDB, lalu buat token dengan akses tulis dan baca ke bucket tersebut.

### 3. Migrasi

```
buka file migrasi.py di vscode atau software sejenisnya dan jalankan/ run
```

Skrip ini membaca tabel `pemakaian`, memvalidasi data, menulis ke measurement `pemakaian_listrik`, lalu membandingkan jumlah dan total energi dengan data sumber. Skrip ini aman dijalankan ulang karena titik data diidentifikasi oleh measurement, tag, dan timestamp.

### 4. CRUD di InfluxDB

Urutan yang disarankan:

```
python create.py     # Create: menambah titik demo (id_perangkat 999)
python update.py     # Update: menulis ulang titik demo dengan nilai baru
python delete.py     # Delete: menghapus titik demo saja
```

Setiap langkah dapat dicek dengan query di `query_influx.flux`, bagian nomor 4. Setelah delete, hasilnya kosong.

## Hasil Verifikasi

| Pemeriksaan | Hasil |
|---|---|
| Jumlah data migrasi | 7 titik, sama dengan jumlah baris `pemakaian` |
| Total energi | Dibandingkan dengan `SUM(energi_kwh)` di MySQL |
| Tag | Dicocokkan dengan master data MySQL (lihat lembar kerja) |
| CRUD | Create, update, dan delete berhasil. Bukti ada di `evidence/` |

Rincian lengkap ada di `docs/lembar_kerja_modul_15.md`, dan rancangan ada di `target-db/mapping.md`.

