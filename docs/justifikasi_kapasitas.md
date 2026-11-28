# Justifikasi Kapasitas: Kasus 17 Karnaval Sepeda Hias Karanganyar

Dokumen ini menjelaskan asal setiap angka `capacity` (sepeda/menit) di
`cases/scenarios/case_17_karnaval_sepeda.yaml`: rumus, sumber data, asumsi, dan analisis sensitivitasnya.

## 1. Konteks dan batas klaim

- Kejadian: karnaval sepeda hias HUT RI ke-78, Jumat 18 Agustus 2023, Alun-alun Karanganyar, lewat Jl. Lawu,
  atraksi di panggung kehormatan depan Rumah Dinas Bupati, finis Stadion R.M. Said.
  Sekitar 1.500 peserta (OPD, BUMD, sekolah, masyarakat umum). Sumber:
  [Solopos/Espos](https://solopos.espos.id/ada-kupu-kupu-raksasa-hingga-tokoh-wayang-di-karnaval-sepeda-hias-karanganyar-1716284).
- Berita melaporkan acara **berjalan lancar**. Model ini **bukan** rekonstruksi kemacetan yang terjadi, melainkan
  perhitungan **kapasitas fisik potensial** (batas atas) jaringan jalan rute karnaval, untuk melihat di mana
  bottleneck-nya jika hiasan besar dan atraksi dimasukkan.
- Graf: 20 simpul, 22 edge, dibangun dari `data/rute_maps/node_rute.csv` (belokan dan titik tujuan 3 rute, titik
  berjarak ≤25 m digabung). Rute yang berbagi jalan fisik yang sama (Jl. Lawu, Cipto Mangun Kusumo) memakai edge
  yang sama, sehingga kapasitasnya dipakai bersama, tidak dijumlahkan.

## 2. Rumus

```
          ⎢ W_jalan − W_penonton ⎥
   n  =   ⎢ ────────────────────── ⎥          jumlah lajur sepeda yang muat
          ⎣        w_lajur       ⎦

                 60 · v
   C  =  n  ·    ──────                         kapasitas edge (sepeda/menit)
                   s

   w_lajur  =  (1 − p) · w_biasa  +  p · w_hias  +  c
```

Kapasitas titik atraksi (event Jl. Lawu):

```
               N_slot · 60                    ⎢ W_atraksi ⎥
   C_event  =  ───────────       N_slot  =    ⎢ ───────── ⎥
                 t_stop                       ⎣  w_lajur  ⎦
```

Setelah event: `capacity(7→8) = min(capacity normal, C_event)`.

## 3. Parameter dan sumbernya

| Simbol | Arti | Nilai | Status |
|---|---|---|---|
| W_jalan | Lebar jalan | Lihat tabel 4 | Ukuran manual dari Google Maps (kasar), sebagian asumsi |
| W_penonton | Lebar yang hilang akibat penonton di tepi jalan | 1,0 m total | Asumsi. Berita hanya menyebut warga menonton di pinggir jalan. |
| w_biasa | Lebar sepeda biasa (stang) | 0,6 m | Asumsi |
| w_hias | Lebar sepeda dengan hiasan besar (kupu-kupu raksasa, kapal) | 2,0 m | **Asumsi.** Berita menyebut keberadaannya, tanpa ukuran. |
| p | Proporsi peserta berhiasan besar | 20% | **Asumsi** |
| c | Jarak aman samping | 0,3 m | Asumsi |
| w_lajur | Hasil rumus: 0,8·0,6 + 0,2·2,0 + 0,3 | 1,18 m | Turunan |
| v | Kecepatan iring-iringan | 1,5 m/dtk (~5,4 km/jam) | Asumsi |
| s | Jarak antar sepeda searah (1,8 m panjang sepeda + 1,2 m jarak aman) | 3,0 m | Asumsi |
| per lajur | 60·v / s | 30 sepeda/menit | Turunan |
| W_atraksi | Lebar zona berhenti tampil di depan panggung | 6 m | **Asumsi** |
| t_stop | Lama satu rombongan berhenti tampil | 10 detik | **Asumsi.** Berita tidak menyebut durasi henti. |
| Jumlah peserta | Total demand | ~1.500 | **Dari berita** (Ketua Panitia) |

Catatan regulasi sebagai pegangan konsep: Permenhub PM 59 Tahun 2020 tentang Keselamatan Pesepeda di Jalan
mendefinisikan lajur sepeda sebagai bagian jalur yang memiliki lebar cukup untuk dilewati satu sepeda.
Pemberitaan juga menyebut aturan yang melarang pesepeda berjajar lebih dari 2 pada lalu lintas normal
(perlu dicek ke teks aslinya sebelum dikutip). Pada karnaval jalan ditutup, sehingga model mengasumsikan sepeda
boleh berjajar sebanyak lebar efektif jalan memungkinkan.

## 4. Lebar jalan per edge

| Edge | Jalan | W (m) | n | C | Dasar lebar |
|---|---|---|---|---|---|
| 0→1, 1→2, 2→3, 3→4, 4→5 | Ruas keluar alun-alun dan lengan rute 1 | 18 | 14 | 420 | Palur–Karanganyar (ukuran Maps). **Pemetaan ke ruas CSV adalah asumsi.** |
| 5→6 | Jl. Nyi Ageng Karang | 6 | 4 | 120 | Asumsi, belum terukur |
| 1→14, 14→15 | Lengan rute 2 | 4,3 | 2 | 60 | Raya Papahan (ukuran Maps). Pemetaan asumsi. |
| 15→6, 6→7, 7→8 | Jl. Lawu | 17 | 13 | 390 | Ukuran Maps (16,93 m dibulatkan 17) |
| 1→17, 17→18, 18→19, 19→7 | Lengan rute 3, Jl. Sukoharjo–Karanganyar | 12,4 | 9 | 270 | Ukuran Maps |
| 8→9, 8→16, 16→9 | Konektor dan Jl. Tentara Pelajar | 6 | 4 | 120 | Asumsi, belum terukur |
| 9→10 | Jl. Cipto Mangun Kusumo | 4 | 2 | 60 | Ukuran Maps (~4 m) |
| 10→11, 11→12, 12→13 | Menuju gerbang stadion | 4 | 2 | 60 | Asumsi: sama dengan Cipto (fishbone: funnel ke gerbang sempit stadion) |

Contoh hitung Jl. Cipto Mangun Kusumo:

```
        ⎢ 4 − 1,0 ⎥
   n =  ⎢ ─────── ⎥ = ⌊2,54⌋ = 2        C = 2 · 30 = 60 sepeda/menit
        ⎣  1,18   ⎦
```

Semua ukuran lebar jalan berasal dari pengukuran manual di Google Maps dan sangat kasar. Karena itu hasil
dilengkapi analisis sensitivitas (bagian 7).

## 5. Fokus 1: hiasan besar (Machine/Material)

Hiasan besar memperbesar w_lajur, sehingga lebar efektif jalan yang sama memuat lebih sedikit lajur:

| Kondisi | w_lajur | n di Cipto (4 m) | Kapasitas Cipto | Max-flow jaringan |
|---|---|---|---|---|
| Tanpa hiasan besar (p = 0) | 0,90 m | 3 | 90 | 90 |
| Dengan hiasan besar (p = 20%) | 1,18 m | 2 | 60 | 60 |

Efek paling terasa di ruas tersempit, yaitu Cipto Mangun Kusumo (~4 m), sehingga max-flow turun sepertiga.

## 6. Fokus 2: atraksi di depan panggung kehormatan (Method)

Berita menyebut peserta menampilkan atraksi di depan panggung kehormatan Rumdin Bupati setelah melewati Jl. Lawu.
Karena berhenti tampil, titik itu berperan sebagai "server" dengan N_slot posisi dan waktu layanan t_stop:

```
              5 · 60
   C_event =  ──────  =  30 sepeda/menit        (turun dari 390)
               10
```

Ruas yang dipakai adalah edge 7→8: satu-satunya bagian Jl. Lawu yang dilewati ketiga rute (rute 3 bergabung di
simpul 7). Event dimodelkan sebagai `DYNAMIC_EDGE_CAPACITY` pada edge ini, `new_capacity: 30.0`.

Hasil (Ford-Fulkerson dan Dinic identik):

| Kondisi | Max-flow | Min-cut |
|---|---|---|
| Normal | 60 sepeda/menit | Ruas Cipto sampai stadion (9→10 dst.) |
| Setelah atraksi | 30 sepeda/menit | **Pindah ke edge 7→8 (Jl. Lawu)** |

Waktu tempuh teoretis untuk melewatkan 1.500 peserta: 1500/60 = 25 menit (normal) dan 1500/30 = 50 menit
(setelah atraksi). Angka ini adalah batas fisik terbaik, bukan durasi nyata acara.

## 7. Analisis sensitivitas

Satu parameter divariasikan, parameter lain tetap nilai dasar. Kolom terakhir adalah max-flow setelah event.

| Parameter | Nilai | Max-flow normal | C_event | Max-flow setelah event |
|---|---|---|---|---|
| **Dasar** | p 20%, W Cipto 4 m, t_stop 10 s | 60 | 30 | 30 |
| Proporsi hiasan besar p | 0% | 90 | 36 | 36 |
| | 40% | 60 | 24 | 24 |
| | 60% | 30 | 18 | 18 |
| Lebar Cipto | 3 m | 30 | 30 | 30 |
| | 5 m | 90 | 30 | 30 |
| Kecepatan v | 1,0 m/dtk | 40 | 30 | 30 |
| | 2,0 m/dtk | 80 | 30 | 30 |
| Lama henti t_stop | 5 detik | 60 | 60 | **60 (tidak turun)** |
| | 20 detik | 60 | 15 | 15 |
| | 30 detik | 60 | 10 | 10 |
| Lebar penonton | 0 m | 90 | 30 | 30 |
| | 2 m | 30 | 30 | 30 |

Kesimpulan sensitivitas:

1. Max-flow normal sangat peka terhadap lebar Cipto, p, dan v, karena semuanya menentukan jumlah lajur di ruas
   tersempit. Galat ±1 m pada lebar jalan mengubah max-flow normal 30 hingga 90.
2. Dampak event bersifat **ambang**: atraksi baru menurunkan max-flow jika C_event lebih kecil dari kapasitas
   normal jaringan (di sini 60). Pada t_stop = 5 detik, atraksi tidak berpengaruh.
3. Pola kualitatif (bottleneck berpindah dari ruas sempit Cipto ke Jl. Lawu saat atraksi) tahan terhadap
   sebagian besar variasi parameter, tetapi **nilai absolut** tidak boleh dianggap prediksi nyata.

## 8. Keterbatasan

- Lebar jalan diukur kasar dari Google Maps dan sebagian ruas hanya asumsi.
- w_hias, p, v, s, W_atraksi, dan t_stop adalah asumsi. Berita tidak menyediakannya.
- Model statis per edge: tidak memodelkan antrean, kecepatan heterogen anak dan dewasa, kendaraan pengiring,
  atau waktu keberangkatan bertahap.
- Kapasitas adalah batas atas, bukan arus yang benar-benar terjadi.
- Pemetaan nama jalan ke ruas tak bernama di CSV (Palur–Karanganyar, Raya Papahan) adalah asumsi.

## 9. Referensi

- Solopos/Espos, karnaval sepeda hias Karanganyar, 18 Agustus 2023 (link di bagian 1).
- Permenhub PM 59 Tahun 2020 tentang Keselamatan Pesepeda di Jalan:
  https://peraturan.bpk.go.id/Download/141443/PM_59_TAHUN_2020.pdf
- Data rute: `data/rute_maps/node_rute.csv`, `data/rute_maps/jalur_rute.csv` (Google Maps).
