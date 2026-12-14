**Create: Menambah titik data uji (id\_perangkat=999):**

docker exec influxdb influx write -b monitoring\_listrik -p s "pemakaian\_listrik,id\_perangkat=999,id\_ruangan=999,kode\_ruangan=UJI,id\_jenis=0 energi\_kwh=1.5,daya\_watt=500.0 1793491200"



**Read: Membaca data uji pada rentang waktu 1 detik:**

docker exec influxdb influx query "from(bucket: \\"monitoring\_listrik\\") |> range(start: 2026-11-01T00:00:00Z, stop: 2026-11-01T00:00:01Z) |> filter(fn: (r) => r.id\_perangkat == \\"999\\")"



**Update: InfluxDB tidak punya UPDATE. Titik yang sama ditulis ulang (measurement, tag, dan timestamp sama) dengan nilai baru:**

docker exec influxdb influx write -b monitoring\_listrik -p s "pemakaian\_listrik,id\_perangkat=999,id\_ruangan=999,kode\_ruangan=UJI,id\_jenis=0 energi\_kwh=2.5,daya\_watt=500.0 1793491200"



**Delete: Menghapus berdasarkan rentang waktu dan predicate tag:**

docker exec influxdb influx delete --bucket monitoring\_listrik --start 2026-11-01T00:00:00Z --stop 2026-11-01T00:00:01Z --predicate "\_measurement=\\"pemakaian\_listrik\\" AND id\_perangkat=\\"999\\""

