--Skenario 1 UPDTAE + COMMIT
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- menunggu
 
START TRANSACTION;
 
UPDATE peringatan_uji
SET status_notifikasi = 'terkirim'
WHERE id_peringatan = 103;
 
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- terkirim
 
COMMIT;
 
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- terkirim (tersimpan)

--SKenario 2 UPDATE + ROLLBACK
START TRANSACTION;
 
UPDATE peringatan_uji
SET status_notifikasi = 'dibaca'
WHERE id_peringatan = 103;
 
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- dibaca (hanya di sesi ini)
 
ROLLBACK;
 
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- kembali 'terkirim'

--Skenario 3 Beberapa Operasi + COMMIT
INSERT INTO pemakaian_uji (id_perangkat, waktu_catat, energi_kwh, daya_watt)
VALUES (1, '2026-10-10 09:05:30', 3.400, 3400.00);
 
INSERT INTO peringatan_uji (id_ruangan, id_batas, waktu_peringatan, nilai_pemakaian, status_notifikasi)
VALUES (1, 1, '2026-10-10 09:05:30', 26.100, 'menunggu');
 
UPDATE peringatan_uji
SET status_notifikasi = 'terkirim'
WHERE id_peringatan = LAST_INSERT_ID();
 
COMMIT;
 
-- Verifikasi
SELECT id_pemakaian, id_perangkat, waktu_catat, energi_kwh
FROM pemakaian_uji
WHERE id_perangkat = 1 AND waktu_catat = '2026-10-10 09:05:30';   -- 1 baris
 
SELECT * FROM peringatan_uji ORDER BY id_peringatan DESC LIMIT 2; -- id 104 (terkirim) dan 103

--Skenario 4 Transaksi dengan kesalahan
START TRANSACTION;
 
UPDATE peringatan_uji
SET status_notifikasi = 'dibaca'
WHERE id_peringatan = 103;                 -- berhasil
 
INSERT INTO peringatan_uji (id_peringatan, id_ruangan, id_batas, nilai_pemakaian, status_notifikasi)
VALUES (103, 2, 1, 20.000, 'menunggu');    -- GAGAL: ERROR 1062 Duplicate entry '103'
 
-- Cek: UPDATE di atas masih terlihat, transaksi belum otomatis batal
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- dibaca
 
ROLLBACK;
 
SELECT id_peringatan, status_notifikasi FROM peringatan_uji WHERE id_peringatan = 103;   -- terkirim
