USE db_monitoring_listrik;
 
CREATE INDEX idx_pemuji_waktu_perangkat
    ON pemakaian_uji (waktu_catat, id_perangkat, energi_kwh);
 
ANALYZE TABLE pemakaian_uji;
 
SHOW INDEX FROM pemakaian_uji;
