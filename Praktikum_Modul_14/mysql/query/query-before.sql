SELECT
    r.kode_ruangan,
    r.nama_ruangan,
    jr.nama_jenis,
    COUNT(*)          AS jumlah_pencatatan,
    SUM(p.energi_kwh) AS total_kwh
FROM pemakaian_uji p
JOIN perangkat_pengukur pp ON p.id_perangkat = pp.id_perangkat
JOIN ruangan r             ON pp.id_ruangan  = r.id_ruangan
JOIN jenis_ruangan jr      ON r.id_jenis     = jr.id_jenis
WHERE DATE(p.waktu_catat) BETWEEN '2026-10-01' AND '2026-10-07'
GROUP BY r.id_ruangan, r.kode_ruangan, r.nama_ruangan, jr.nama_jenis
ORDER BY total_kwh DESC;
