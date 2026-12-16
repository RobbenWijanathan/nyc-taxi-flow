from pathlib import Path
import json
root=Path(__file__).resolve().parent.parent
old=json.loads((root/'speaker-id.json').read_text(encoding='utf-8'))
mapnote={
 'title':'Manhattan mencakup 87,4%', 'seconds':60,
 'memory':'Pastikan penyebutnya jelas: penjemputan yang dipetakan ke NYC',
 'visual':'Mulai dari peta di kiri, tunjuk Manhattan dan JFK di Queens, lalu baca batang pangsa borough di kanan. Jelaskan skala logaritmik pada warna peta.',
 'script':[
  'Sekarang kita tempatkan catatan penjemputan di peta. Batas setiap bentuk mengikuti zona taksi pada data geografis proyek. Warna yang lebih gelap menunjukkan lebih banyak penjemputan di zona tersebut.',
  'Manhattan mencakup sekitar 87,4 persen penjemputan yang dipetakan ke lima borough New York. Perhatikan penyebutnya: angka ini memakai kelompok yang berhasil dipetakan ke NYC. Cakupannya sekitar 99,82 persen dari seluruh penjemputan valid.',
  'Warna menggunakan skala logaritmik supaya zona yang lebih sepi tetap terlihat. Jadi, dua warna yang tampak mirip belum tentu berarti jumlahnya hampir sama. Ini menunjukkan volume per zona, bukan kepadatan per luas wilayah.'
 ],
 'transition':'Peta menunjukkan konsentrasi secara geografis. Sekarang kita lihat zona mana yang berada di urutan teratas.',
 'boundary':'Peta mencakup 11.558.528 penjemputan di lima borough; 20.279 catatan di luar cakupan atau dengan ID tidak diketahui tidak masuk. Log warna memakai jumlah per zona, bukan kepadatan atau permintaan yang belum terpenuhi.'
}
weekend={
 'title':'Pola akhir pekan berbeda antarborough', 'seconds':60,
 'memory':'Persentase besar perlu dibaca bersama jumlah hariannya',
 'visual':'Bandingkan Brooklyn dan Manhattan pada grafik perubahan di kiri. Gunakan tabel di kanan untuk menunjukkan besarnya aktivitas harian masing-masing borough.',
 'script':[
  'Ketika kita bandingkan hari kerja dengan akhir pekan, polanya berbeda antarborough. Di Brooklyn, rata-rata penjemputan per hari naik sekitar 107 persen: dari sekitar tiga ribu menjadi lebih dari enam ribu.',
  'Manhattan hanya berubah sekitar 0,3 persen. Tetapi lihat tabelnya: rata-rata hariannya tetap sekitar seratus sepuluh ribu. Jadi, pertumbuhan persentase terbesar tidak sama dengan jumlah penjemputan terbesar.',
  'Perbandingan ini sudah membagi jumlah catatan dengan banyaknya hari: 65 hari kerja dan 27 hari akhir pekan. Masing-masing borough dibandingkan dengan rata-rata hari kerjanya sendiri. Penyebab perbedaannya masih perlu diteliti.'
 ],
 'transition':'Kita sudah melihat kapan dan di mana aktivitas tercatat. Sekarang kita beralih ke karakter perjalanan dan biaya yang menyertainya.',
 'boundary':'Ini perubahan relatif dalam rata-rata per hari, bukan pangsa perjalanan. Staten Island naik 33,4% dari sekitar 13,7 menjadi 18,2 penjemputan per hari. Periode, pelaporan, dan ketersediaan taksi dapat memengaruhi pola.'
}
arr=[old[0],old[1],old[2],mapnote,old[3],weekend,old[4],old[5],old[6],old[7]]
sources=[
 'Notebook nyc_yellow_taxi_2026.ipynb, historical EDA introduction, cells 11-12. August 1-October 31, 2026. Valid pickup records: 11,578,807.',
 'Notebook EDA 6.1, cell 14. Mean daily valid pickups: 107,635.580645 in August; 129,200.866667 in September; 140,841.225806 in October. October/August minus one = 30.8500637%.',
 'Notebook EDA 6.2, cell 16. Thursday at 18:00: 136,184 pickups across 13 Thursdays = 10,475.6923 per date. Every weekday-hour uses its own date denominator.',
 'Notebook EDA 6.3a, cell 20; dataset/taxi_zones.geojson and taxi_zone_lookup.csv. Independently verified city total 11,558,528; Manhattan 10,101,214 (87.391872%); excluded 20,279; coverage 99.824861%. Editable map uses supplied WGS84 boundaries with longitude scaled by cos(40.7 degrees). Log scale 1-504,013 pickups; zero is gray. Eight historical EDA figures are in scope; forecast diagnostics are outside Sections 05-06.',
 'Notebook EDA 6.3, cell 18. Top eight named zone counts sum to 3,207,187, or 27.698769% of all 11,578,807 valid pickup records. Upper East Side South: 504,013.',
 'Notebook EDA 6.3b, cell 22. Weekend mean / weekday mean minus one, using 27 weekend dates and 65 weekday dates. Brooklyn: 6366.666667 / 3074.769231 minus one = 107.061610%. Manhattan: 110047.481481 / 109691.261538 minus one = 0.324748%. All five borough aggregates match independent Parquet verification.',
 'Notebook historical EDA introduction, cells 11-12; accepted paid-trip quality rules in cell 8. Accepted population: 10,881,476. Records pass plausibility filters; payment settlement is not separately verified.',
 'Notebook EDA 6.4, cell 24. Approximate median distances displayed: JFK 17.0, LaGuardia 9.4, other zones 1.9 miles. Median recorded charges: USD 88.46, 70.76, 23.72. Accepted counts: 434,266; 294,255; 10,152,955.',
 'Notebook EDA 6.5, cell 26. Accepted trips 10,881,476; total recorded charges USD 342,357,959.74. 10+ mile band: 869,996 trips and USD 73,027,057.15. Fractions used for native percentage charts; displayed percentages rounded separately.',
 'Notebook EDA 6.6, cell 28. Accepted trips with distance 2-3 miles inclusive. Native line chart uses independently verified exact discrete medians. Weekday extrema: 10.65 minutes at 04:00 and 20.8166667 at 11:00, matching notebook rounded findings. These are pooled trip medians, not averages of daily medians. Routes and other conditions are uncontrolled.'
]
for i,(v,source) in enumerate(zip(arr,sources),1):v['slide']=i;v['sources']=source
arr[2]['transition']='Dari pola waktu, kita beralih ke peta kota untuk melihat persebaran penjemputannya.'
arr[4]['transition']='Lokasinya sudah terlihat. Apakah aktivitas di setiap borough berubah ketika akhir pekan tiba?'
(root/'complete56/speakers-id.json').write_text(json.dumps(arr,ensure_ascii=False,indent=2),encoding='utf-8')
