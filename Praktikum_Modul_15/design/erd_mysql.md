# ERD Database MySQL: db_monitoring_listrik

Diagram ini menggambarkan struktur tabel di MySQL/MariaDB sebagai sumber data.
Tabel uji (`pemakaian_uji`, `peringatan_uji`, `tes_satu_index`, `tes_dua_index`) tidak ditampilkan karena hanya dipakai untuk uji coba.

Diagram ditulis dalam format Mermaid dan akan tampil otomatis di GitHub.

```mermaid
erDiagram
    JENIS_RUANGAN {
        int id_jenis PK
        varchar nama_jenis
    }

    RUANGAN {
        int id_ruangan PK
        varchar kode_ruangan
        varchar nama_ruangan
        int id_jenis FK
    }

    PERANGKAT_PENGUKUR {
        int id_perangkat PK
        int id_ruangan FK
        varchar kode_perangkat
        enum status
    }

    PEMAKAIAN {
        bigint id_pemakaian PK
        int id_perangkat FK
        datetime waktu_catat
        decimal energi_kwh
        decimal daya_watt
    }

    BATAS_PEMAKAIAN {
        int id_batas PK
        int id_jenis FK
        decimal nilai_batas_kwh
        enum periode
    }

    PERINGATAN {
        bigint id_peringatan PK
        int id_ruangan FK
        int id_batas FK
        datetime waktu_peringatan
        decimal nilai_pemakaian
        enum status_notifikasi
    }

    PENGGUNA {
        int id_pengguna PK
        varchar nama
        varchar username
        varchar password
        enum peran
    }

    JENIS_RUANGAN ||--o{ RUANGAN : "dimiliki"
    JENIS_RUANGAN ||--o{ BATAS_PEMAKAIAN : "punya batas"
    RUANGAN ||--o{ PERANGKAT_PENGUKUR : "dipasangi"
    PERANGKAT_PENGUKUR ||--o{ PEMAKAIAN : "mencatat"
    RUANGAN ||--o{ PERINGATAN : "memicu"
    BATAS_PEMAKAIAN ||--o{ PERINGATAN : "dasar"
```

## Keterangan Relasi

| Relasi | Foreign key | Keterangan |
|---|---|---|
| `jenis_ruangan` ke `ruangan` | `ruangan.id_jenis` | Satu jenis ruangan dimiliki banyak ruangan |
| `jenis_ruangan` ke `batas_pemakaian` | `batas_pemakaian.id_jenis` | Batas pemakaian ditentukan per jenis ruangan |
| `ruangan` ke `perangkat_pengukur` | `perangkat_pengukur.id_ruangan` | Satu ruangan dapat dipasangi banyak perangkat |
| `perangkat_pengukur` ke `pemakaian` | `pemakaian.id_perangkat` | Setiap perangkat mencatat banyak data pemakaian |
| `ruangan` ke `peringatan` | `peringatan.id_ruangan` | Peringatan dicatat untuk ruangan tertentu |
| `batas_pemakaian` ke `peringatan` | `peringatan.id_batas` | Peringatan dibuat berdasarkan batas yang dilanggar |

Tabel `pengguna` tidak memiliki relasi ke tabel lain.

## Catatan Migrasi

Hanya tabel `pemakaian` yang dimigrasikan ke InfluxDB. Tabel lain tetap di MySQL. Pemetaan lengkapnya ada di `target-db/mapping.md`.
