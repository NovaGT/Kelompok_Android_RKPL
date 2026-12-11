**Proyek Perancangan Basis Data**

**4. Persiapan Praktikum & Pre-Test**

1\. Mengapa perancangan struktur basis data harus berangkat dari
pemahaman proses bisnis organisasi?

Karena struktur basis data harus sesuai dengan kebutuhan dan aktivitas
organisasi. Dengan memahami proses bisnis, perancang dapat menentukan
data yang dibutuhkan, hubungan antar-data, serta menghindari kesalahan
dan duplikasi data.

2\. Bagaimana cara memastikan struktur data pada DBMS tujuan tetap
selaras dengan kebutuhan data organisasi?

Dengan melakukan analisis kebutuhan data, memetakan struktur basis data
lama ke DBMS tujuan, menyesuaikan tipe data dan relasi tabel, serta
melakukan pengujian untuk memastikan data tetap akurat dan sesuai
kebutuhan.

3\. Operasi dasar apa saja yang wajib dibuktikan saat unjuk kerja pada
DBMS tujuan migrasi?

Operasi dasar yang wajib dibuktikan adalah CRUD (*Create, Read, Update,
Delete*), yaitu:

- Create: Menambahkan data baru.

- Read: Membaca atau menampilkan data.

- Update: Mengubah data yang sudah ada.

- Delete: Menghapus data.

**5. Langkah Kerja Praktikum Alokasi waktu pelaksanaan:**

1\. Tinjau ulang alur proses bisnis organisasi yang diangkat oleh
kelompok.

> 1.1 Tinjau proses bisnis dan rancangan
>
> <img src="/mnt/user-data/outputs/docs/media/image1.png"
> style="width:6.49306in;height:4.77778in" />

| **No.** | **Proses Bisnis Utama**                   | **Tabel di MySQL**                                           | **Struktur/Koleksi di DBMS Tujuan**                                                                                                          |
|---------|-------------------------------------------|--------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------|
| 1       | Pencatatan pemakaian energi per perangkat | pemakaian (JOIN perangkat_pengukur, ruangan saat ekstraksi)  | Measurement pemakaian_listrik: timestamp dari waktu_catat; tag id_perangkat, id_ruangan, kode_ruangan, id_jenis; field energi_kwh, daya_watt |
| 2       | Pemantauan batas dan peringatan           | batas_pemakaian, peringatan (tetap di MySQL)                 | Tidak dimigrasikan. Agregasi dari InfluxDB dibandingkan dengan batas di MySQL oleh aplikasi                                                  |
| 3       | Pengelolaan master data dan akun          | pengguna, jenis_ruangan, ruangan, perangkat_pengukur (tetap) | Tidak dimigrasikan. Hanya id_ruangan, kode_ruangan, id_jenis yang disalin sebagai tag                                                        |

> 1.2 Cek kesesuaian data MySQL dan InfluxDB
>
> A. **Cocokkan tag dengan master data di MySQL**
>
> <img src="/mnt/user-data/outputs/docs/media/image2.png"
> style="width:6.49306in;height:1.99306in" />
>
> **Membandingkan hasilnya dengan tag di InfluxDB**
>
> <img src="/mnt/user-data/outputs/docs/media/image3.png"
> style="width:6.49306in;height:3.13194in" />
>
> B. **Cocokkan jumlah data**
>
> <img src="/mnt/user-data/outputs/docs/media/image4.png"
> style="width:6.49306in;height:3.125in" />

2\. Pastikan seluruh rancangan entitas, atribut, relasi, dan skema di
MySQL/MariaDB maupun DBMS tujuan sudah sesuai dengan proses bisnis
tersebut.

Perintah Select:

<img src="/mnt/user-data/outputs/docs/media/image5.png"
style="width:6.49097in;height:1.31458in" />

Hasil Select:

<img src="/mnt/user-data/outputs/docs/media/image6.png"
style="width:6.5in;height:3.41667in" />

Hasil Insert

<img src="/mnt/user-data/outputs/docs/media/image7.png"
style="width:6.49097in;height:3.33333in" />

Hasil Update

<img src="/mnt/user-data/outputs/docs/media/image8.png"
style="width:6.5in;height:3.37014in" />

Hasil Delete

<img src="/mnt/user-data/outputs/docs/media/image9.png"
style="width:6.48125in;height:3.43542in" />

3\. Lengkapi skrip pembuatan struktur dan data uji agar database dapat
dijalankan ulang dengan bersih

**6. LEMBAR KERJA PRAKTIKUM**

**A. Identitas Proyek Kelompok**

<table>
<colgroup>
<col style="width: 31%" />
<col style="width: 68%" />
</colgroup>
<thead>
<tr class="header">
<th><strong>Komponen</strong></th>
<th><strong>Keterangan</strong></th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td><strong>Nama kelompok</strong></td>
<td>Kelompok Android</td>
</tr>
<tr class="even">
<td><strong>Anggota kelompok (NIM &amp; Nama)</strong></td>
<td><p>Dwi Riski Nugroho (264311066)</p>
<p>Nova (264311080)</p>
<p>R. Nabil Wijaya Pratama (264311082)</p></td>
</tr>
<tr class="odd">
<td><strong>Objek &amp; proses bisnis organisasi</strong></td>
<td><p>Objek: <strong>Sistem Monitoring Penggunaan Energi Listrik
Kampus</strong>.</p>
<p>Proses bisnis: (1) perangkat pengukur mencatat pemakaian energi
listrik per ruangan; (2) pemakaian dibandingkan dengan batas pemakaian
lalu sistem membuat peringatan yang statusnya berubah (menunggu,
terkirim, dibaca, gagal); (3) admin mengelola data master (jenis
ruangan, ruangan, perangkat pengukur) dan akun pengguna.</p></td>
</tr>
<tr class="even">
<td><strong>DBMS sumber</strong></td>
<td>MySQL/MariaDB (MySQL 8.4.3, database db_monitoring_listrik, seluruh
tabel memakai InnoDB)</td>
</tr>
<tr class="odd">
<td><strong>DBMS tujuan migrasi</strong></td>
<td>InfluxDB v2.10.1 (Time Series Database), bucket
monitoring_listrik</td>
</tr>
<tr class="even">
<td><strong>Tautan repositori Git</strong></td>
<td>https://github.com/NovaGT/Kelompok_Android_RKPL.git</td>
</tr>
</tbody>
</table>

**B. Pemetaan Proses Bisnis ke Struktur Database**

<table>
<colgroup>
<col style="width: 5%" />
<col style="width: 26%" />
<col style="width: 31%" />
<col style="width: 36%" />
</colgroup>
<thead>
<tr class="header">
<th><strong>No.</strong></th>
<th><strong>Proses Bisnis Utama</strong></th>
<th><strong>Tabel di MySQL (Jika Tetap)</strong></th>
<th><strong>Struktur / Koleksi di DBMS Tujuan</strong></th>
</tr>
</thead>
<tbody>
<tr class="odd">
<td>1</td>
<td><p><strong>Pencatatan pemakaian energi listrik</strong></p>
<p>Perangkat pengukur mengirim data terus-menerus (append-only) dan
dibaca per rentang waktu untuk grafik konsumsi dan total kWh per
ruangan.</p></td>
<td><p>Tidak tetap: tabel pemakaian dimigrasikan.</p>
<p>Tabel perangkat_pengukur dan ruangan tetap di MySQL dan hanya dipakai
saat ekstraksi (JOIN).</p></td>
<td><p>Measurement pemakaian_listrik pada bucket monitoring_listrik.</p>
<p>Timestamp: waktu_catat (WIB ke UTC).</p>
<p>Tag: id_perangkat, id_ruangan, kode_ruangan, id_jenis.</p>
<p>Field: energi_kwh, daya_watt (float).</p>
<p>Kolom id_pemakaian tidak dibawa.</p></td>
</tr>
<tr class="even">
<td>2</td>
<td><p><strong>Pemantauan batas pemakaian dan peringatan</strong></p>
<p>Hasil agregasi pemakaian dibandingkan dengan batas, lalu peringatan
dicatat dan statusnya sering diubah.</p></td>
<td><p>Tetap di MySQL: batas_pemakaian, peringatan.</p>
<p>Alasan: butuh foreign key (ke ruangan dan batas_pemakaian), UPDATE
status, dan transaksi.</p></td>
<td><p>Tidak ada struktur tujuan untuk data ini.</p>
<p>InfluxDB hanya menyediakan agregasi total kWh per ruangan (membawa
tag id_jenis) yang dibandingkan dengan batas_pemakaian di MySQL oleh
aplikasi/script.</p></td>
</tr>
<tr class="odd">
<td>3</td>
<td><p><strong>Pengelolaan data master dan akun pengguna</strong></p>
<p>Admin mengelola jenis ruangan, ruangan, perangkat, dan akun.</p></td>
<td><p>Tetap di MySQL: pengguna, jenis_ruangan, ruangan,
perangkat_pengukur.</p>
<p>Alasan: data master kecil, berelasi lewat foreign key, dan butuh CRUD
biasa serta pengamanan password.</p></td>
<td><p>Tidak dimigrasikan sebagai tabel/koleksi.</p>
<p>Hanya nilai id_ruangan, kode_ruangan, dan id_jenis yang disalin
sebagai tag pada measurement pemakaian_listrik sebagai penghubung logis
(tanpa foreign key).</p></td>
</tr>
</tbody>
</table>

**C. Bukti Unjuk Kerja CRUD pada DBMS Tujuan**

| Operasi | Perintah yang dijalankan | Hasil / Kondisi Data Setelah Eksekusi |
|---|---|---|
| Select | Query Flux (lihat `../target-db/query_influx.flux`, nomor 4):<br>![Perintah Select](media/image5.png) | ![Hasil Select](media/image10.png) |
| Insert | `python create_satu_file.py` (lihat `../target-db/create_satu_file.py`) | ![Hasil Insert](media/image11.png) |
| Update | `python update_satu_file.py` (lihat `../target-db/update_satu_file.py`) | ![Hasil Update](media/image12.png) |
| Delete | `python delete_satu_file.py` (lihat `../target-db/delete_satu_file.py`) | ![Hasil Delete](media/image13.png) |

Lampiran Screenshot Lebih Jelas:

Perintah Select:

<img src="/mnt/user-data/outputs/docs/media/image5.png"
style="width:6.49097in;height:1.31458in" />

Hasil Select:

<img src="/mnt/user-data/outputs/docs/media/image6.png"
style="width:6.5in;height:3.41667in" />

Catatan: perintah insert, update, dan delete tidak dilakukan langsung
melalui influxdb, namun menggunakan kode program python

Hasil Insert

<img src="/mnt/user-data/outputs/docs/media/image7.png"
style="width:6.49097in;height:3.33333in" />

Hasil Update

<img src="/mnt/user-data/outputs/docs/media/image8.png"
style="width:6.5in;height:3.37014in" />

Hasil Delete

<img src="/mnt/user-data/outputs/docs/media/image9.png"
style="width:6.48125in;height:3.43542in" />

**8. Evaluasi dan Post-Test**

**Soal Post-Test:**

1\. Jelaskan keterkaitan antara proses bisnis organisasi yang Anda pilih
dengan struktur database yang dibuat!

Jawab:

Struktur database kelompok kami dirancang berdasarkan tiga proses bisnis
pada sistem monitoring energi listrik kampus. Setiap proses bisnis
memiliki pola data yang berbeda, sehingga data ditempatkan pada DBMS
yang paling sesuai dengan polanya.

| **Proses bisnis**                                                                                  | **Sifat data**                                                                            | **Struktur database**                                                                                                                                                                                               |
|----------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Pencatatan pemakaian energi.** Perangkat pengukur mengirim data terus-menerus.                   | Append-only, tumbuh cepat, dibaca per rentang waktu.                                      | Tabel pemakaian dimigrasikan ke measurement pemakaian_listrik di InfluxDB. waktu_catat menjadi timestamp; id_perangkat, id_ruangan, kode_ruangan, dan id_jenis menjadi tag; energi_kwh dan daya_watt menjadi field. |
| **Pemantauan batas dan peringatan.** Pemakaian dibandingkan dengan batas, lalu peringatan dibuat.  | Status sering berubah (menunggu, terkirim, dibaca, gagal) dan berelasi lewat foreign key. | batas_pemakaian dan peringatan tetap di MySQL karena butuh foreign key, UPDATE, dan transaksi. Aplikasi membandingkan hasil agregasi InfluxDB dengan batas di MySQL.                                                |
| **Pengelolaan data master dan akun.** Admin mengelola jenis ruangan, ruangan, perangkat, dan akun. | Data kecil, relasional, butuh CRUD biasa dan pengamanan password.                         | pengguna, jenis_ruangan, ruangan, dan perangkat_pengukur tetap di MySQL. Hanya id_ruangan, kode_ruangan, dan id_jenis disalin ke InfluxDB sebagai tag penghubung logis.                                             |

2\. Apa perbedaan cara menjalankan SELECT , INSERT , UPDATE , dan DELETE
antara MySQL dan DBMS tujuan kelompok Anda?

Jawab:

| **Operasi** | **MySQL**                                                                                                                                                 | **InfluxDB (DBMS tujuan)**                                                                                                                                                                                                                                           |
|-------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **SELECT**  | Memakai bahasa SQL dan dapat menggabungkan tabel dengan JOIN. Contoh: SELECT ... FROM pemakaian p JOIN perangkat_pengukur pp ON ... JOIN ruangan r ON ... | Memakai bahasa Flux berbentuk pipeline: from(bucket: "monitoring_listrik") \|\> range(start: ...) \|\> filter(fn: (r) =\> r.kode_ruangan == "RK-101"). Tidak ada JOIN, range() wajib diisi, dan agregasi memakai aggregateWindow() atau sum().                       |
| **INSERT**  | INSERT INTO pemakaian (...) VALUES (...) per baris, pada tabel yang strukturnya sudah ditentukan.                                                         | Menulis titik data (point) dengan line protocol atau script Python (Point(...).tag(...).field(...).time(...) lalu write_api.write()). Tidak ada tabel; measurement terbentuk otomatis saat data pertama ditulis.                                                     |
| **UPDATE**  | UPDATE peringatan SET status_notifikasi = 'terkirim' WHERE id_peringatan = 103;                                                                           | Tidak ada perintah UPDATE. Titik yang sama (measurement, tag, dan timestamp identik) ditulis ulang dengan nilai baru sehingga nilai lama tertimpa (overwrite). Pada praktikum, energi_kwh berubah dari 1.5 menjadi 2.5, dan pada script Python dari 2.5 menjadi 3.5. |
| **DELETE**  | DELETE FROM tabel WHERE kondisi; dapat dilakukan per baris, berdasarkan primary key atau nilai kolom apa pun.                                             | Tidak per baris. Penghapusan memakai delete_api().delete() dengan rentang waktu dan predicate tag, misalnya \_measurement="pemakaian_listrik" AND id_perangkat="999". Tidak bisa berdasarkan nilai field.                                                            |

3\. Kendala apa yang muncul saat mengimplementasikan rancangan ke DBMS
tujuan dan bagaimana kelompok menyelesaikannya?

Jawab:  
Kendala berikut muncul karena perbedaan karakteristik antara MySQL dan
InfluxDB saat rancangan diimplementasikan ke DBMS tujuan.

1.  **InfluxDB tidak mendukung JOIN.** Data ruangan dan jenis ruangan
    tidak dapat dicari saat query. Kelompok mengambilnya lewat JOIN di
    MySQL pada saat ekstraksi, lalu menyalinnya sebagai tag (id_ruangan,
    kode_ruangan, id_jenis).

2.  **Tidak ada primary key.** Titik data dengan measurement, tag, dan
    timestamp yang sama saling menimpa. Sebelum migrasi, kelompok
    memeriksa duplikat (id_perangkat, waktu_catat) dan hasilnya 0 baris.

3.  **Perbedaan tipe data dan zona waktu.** waktu_catat dianggap WIB
    lalu dikonversi ke UTC, decimal diubah ke float, dan id dijadikan
    string untuk tag. Kelompok juga memeriksa nilai NULL atau negatif (0
    baris) dan perangkat yang tidak terdaftar (0 baris).

4.  **Tidak ada perintah UPDATE.** Kelompok memakai overwrite. Agar
    berhasil, identitas titik pada script update harus sama persis
    dengan script create (id_perangkat 999, kode_ruangan DEMO-CRUD,
    waktu 7 Desember 2026 10:00 WIB). Jika ada yang berbeda, hasilnya
    titik baru, bukan perubahan.

5.  **DELETE tidak dapat dilakukan per baris atau berdasarkan nilai
    field.** Kelompok membatasi rentang waktu pada 7 Desember 2026 WIB
    (dikonversi ke UTC) dan predicate id_perangkat="999", sehingga hanya
    titik demo yang terhapus dan data hasil migrasi tidak tersentuh.

6.  **Tidak semua data cocok untuk InfluxDB.** Kelompok hanya
    memigrasikan tabel pemakaian. Karena tidak ada foreign key lintas
    DBMS, konsistensi dijaga lewat tag, script migrasi, dan aplikasi.

7.  **Token InfluxDB tertulis langsung di kode Python.** Script sudah
    memberi peringatan agar tidak di-push ke repository publik. Sebagai
    perbaikan, token sebaiknya disimpan dalam variabel environment,
    bukan di dalam kode.
