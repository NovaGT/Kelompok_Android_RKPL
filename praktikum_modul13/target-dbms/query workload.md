**Query 1:data satu ruangan pada rentang waktu**

from(bucket: "monitoring\_listrik")
&#x20; |> range(start: 2020-01-01T00:00:00Z, stop: 2030-01-01T00:00:00Z)
&#x20; |> filter(fn: (r) => r.\_measurement == "pemakaian\_listrik" and r.\_field == "energi\_kwh" and r.kode\_ruangan == "RK-101")



**Query 2:total kWh per ruangan per hari**

from(bucket: "monitoring\_listrik")
&#x20; |> range(start: 2020-01-01T00:00:00Z, stop: 2030-01-01T00:00:00Z)
&#x20; |> filter(fn: (r) => r.\_measurement == "pemakaian\_listrik" and r.\_field == "energi\_kwh")
&#x20; |> group(columns: \["kode\_ruangan"])
&#x20; |> aggregateWindow(every: 1d, fn: sum, createEmpty: false)



**Query 3:total kWh per ruangan beserta id\_jenis**

from(bucket: "monitoring\_listrik")
&#x20; |> range(start: 2020-01-01T00:00:00Z, stop: 2030-01-01T00:00:00Z)
&#x20; |> filter(fn: (r) => r.\_measurement == "pemakaian\_listrik" and r.\_field == "energi\_kwh")
&#x20; |> group(columns: \["kode\_ruangan", "id\_jenis"])
&#x20; |> sum()



