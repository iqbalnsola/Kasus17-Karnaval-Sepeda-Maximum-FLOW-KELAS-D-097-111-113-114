# Kasus 17 Max-Flow: Karnaval Sepeda Hias Karanganyar HUT RI ke-78

Simulasi Maximum Flow pada rute karnaval sepeda hias HUT RI ke-78 di Karanganyar, dari Alun-alun Karanganyar menuju Stadion R.M. Said. Dua algoritma dibandingkan, yaitu Ford-Fulkerson (Edmonds-Karp) sebagai baseline dan Dinic sebagai algoritma lanjutan, sebelum dan sesudah event atraksi di Jl. Lawu.

## Identitas Kelompok

| Nama | 3 digit NIM terakhir | GitHub |
| :---- | :---- | :---- |
| Farras Syafiqul Ghazi | 097 | FarrasGhazi |
| M. Ramadhan Kurniawan | 111 | ramarrk |
| Muhammad Akmal Rizqillah | 113 | Akmal7 |
| Muhammad Iqbal | 114 | iqbalnsola |

Kelas D, Politeknik Negeri Bandung. Mata kuliah Matematika Diskrit Lanjut.

## Tautan

| Item | Lokasi |
| :---- | :---- |
| Berita sumber | https://solopos.espos.id/ada-kupu-kupu-raksasa-hingga-tokoh-wayang-di-karnaval-sepeda-hias-karanganyar-1716284 |
| Bukti isu dan screenshot | `docs/bukti_isu/sumber.md` |
| Fishbone | `docs/diagram/fishbone_kasus_17_karnaval_sepeda_terbaru.drawio` |
| Graf rute | `docs/diagram/graf_rute_kasus17_karnaval.drawio` |
| Justifikasi kapasitas | `docs/justifikasi_kapasitas.md` |
| Dokumen kasus | `docs/dokumen_kasus.md` |
| Hasil benchmark | `output/benchmark_maxflow.md` |
| Video YouTube | (isi link) |

## 1. Latar Belakang Isu

Pada Jumat, 18 Agustus 2023, Pemerintah Kabupaten Karanganyar menyelenggarakan karnaval sepeda hias dalam rangka HUT RI ke-78 dengan sekitar 1.500 peserta. Peserta berangkat dari Alun-alun Karanganyar, melewati Jl. Lawu menuju panggung kehormatan di depan Rumah Dinas Bupati, dan berakhir di Stadion R.M. Said.

Dua akar masalah dari diagram fishbone menjadi fokus pemodelan.

| Fokus | Kategori | Penjelasan | Dampak pada model |
| :---- | :---- | :---- | :---- |
| 1. Hiasan berukuran besar (kupu-kupu raksasa dan kapal) | Machine/Material | Hiasan memperlebar ruang yang dipakai tiap sepeda sehingga lebar efektif jalan berkurang | Menentukan `capacity` tiap edge. Efek terbesar ada pada ruas sempit seperti Jl. Cipto Mangun Kusumo (sekitar 4 m) |
| 2. Titik atraksi di depan panggung kehormatan | Method | Peserta berhenti tampil di Jl. Lawu sehingga arus melambat | Event `DYNAMIC_EDGE_CAPACITY` pada edge 7 ke 8 |

Berita melaporkan acara berjalan lancar. Model pada proyek ini membaca kasus sebagai perhitungan kapasitas potensial jalan rute karnaval.

## 2. Pengumpulan Data

### 2.1 Sumber dan metode

Rute dimodelkan dari tiga rute alternatif antara Alun-alun Karanganyar (-7.594776, 110.939914) dan Stadion R.M. Said (-7.596743, 110.959580). Rute dihitung dengan layanan routing Valhalla berbasis data OpenStreetMap memakai mode pedestrian melalui `scripts/ekstrak_rute.py`. Setiap rute dipaksa melewati titik singgah yang berbeda sehingga menghasilkan jalur alternatif. Skrip membagi rute menjadi titik pada setiap belokan dan pada setiap interval sekitar 100 m, lalu menyimpannya ke `data/rute_maps/node_rute.csv` dan `data/rute_maps/peta_rute.html`.

| Rute | Panjang | Jumlah titik |
| :---- | :---- | :---- |
| Rute 1 | 2.716,6 m | 30 |
| Rute 2 | 2.807,8 m | 31 |
| Rute 3 | 2.792,9 m | 29 |

### 2.2 Lebar jalan

Lebar jalan diukur secara manual dari Google Maps sehingga nilainya kasar.

| Jalan | Lebar |
| :---- | :---- |
| Raya Papahan | sekitar 4,3 m |
| Palur-Karanganyar | sekitar 18 m |
| Jl. Lawu | sekitar 17 m |
| Sukoharjo-Karanganyar | sekitar 12,4 m |
| Dr. Cipto Mangunkusumo | sekitar 4 m |

Ruas tanpa nama pada CSV dipetakan ke nama jalan tersebut secara asumsi. Ruas yang belum terukur memakai nilai asumsi 6 m untuk Jl. Nyi Ageng Karang dan konektor, serta 4 m untuk ruas menuju gerbang stadion. Pemetaan lengkap ada pada `docs/justifikasi_kapasitas.md`.

### 2.3 Parameter kapasitas

| Parameter | Nilai | Status |
| :---- | :---- | :---- |
| Lebar sepeda biasa | 0,6 m | Asumsi |
| Lebar sepeda dengan hiasan besar | 2,0 m | Asumsi |
| Proporsi peserta berhiasan besar | 20 persen | Asumsi |
| Jarak aman samping | 0,3 m | Asumsi |
| Lebar yang hilang akibat penonton | 1,0 m | Asumsi |
| Kecepatan iring-iringan | 1,5 m per detik | Asumsi |
| Jarak antar sepeda searah | 3,0 m | Asumsi |
| Lebar zona atraksi | 6 m | Asumsi |
| Lama satu rombongan berhenti tampil | 10 detik | Asumsi |
| Jumlah peserta | sekitar 1.500 | Bersumber dari berita |

## 3. Pemodelan Graf

### 3.1 Penyusunan graf dari tiga rute

Graf dibangun dari `node_rute.csv` yang memuat 90 titik. Titik belokan dan titik tujuan dipakai sebagai node, sedangkan titik interval tidak dipakai. Titik yang berjarak 25 m atau kurang dianggap berada pada lokasi yang sama dan digabung menjadi satu node. Ruas jalan yang dilewati lebih dari satu rute memakai edge yang sama sehingga kapasitas satu jalan tidak terhitung lebih dari sekali.

Hasilnya adalah graf berarah tanpa siklus dengan 20 node, 22 edge, dan 6 jalur dari source ke sink. Source adalah node 0 (Alun-alun Karanganyar) dan sink adalah node 13 (Stadion R.M. Said). Bobot edge adalah panjang ruas dalam meter dan kapasitas edge dalam sepeda per menit.

### 3.2 Struktur ruas pada graf

| Bagian graf | Edge | Dilalui rute | Panjang |
| :---- | :---- | :---- | :---- |
| Alun-alun ke belokan pertama | 0 ke 1 | 1, 2, 3 | 76 m |
| Lengan Rute 1 menuju Jl. Lawu | 1 ke 2 ke 3 ke 4 ke 5 ke 6 | 1 | 1.268 m |
| Lengan Rute 2 menuju Jl. Lawu | 1 ke 14 ke 15 ke 6 | 2 | 1.281 m |
| Lengan Rute 3 menuju Jl. Lawu | 1 ke 17 ke 18 ke 19 ke 7 | 3 | 1.640 m |
| Jl. Lawu bersama Rute 1 dan 2 | 6 ke 7 | 1, 2 | 320 m |
| Jl. Lawu bersama ketiga rute | 7 ke 8 | 1, 2, 3 | 510 m |
| Pilihan langsung sebelum Jl. Cipto Mangun Kusumo | 8 ke 9 | 1, 3 | 113 m |
| Pilihan melalui Jl. Tentara Pelajar | 8 ke 16 ke 9 | 2 | 235 m |
| Ruas akhir menuju stadion | 9 ke 10 ke 11 ke 12 ke 13 | 1, 2, 3 | 431 m |

### 3.3 Kapasitas edge

Kapasitas dihitung dari jumlah lajur sepeda yang muat pada lebar jalan. Lebar satu lajur memperhitungkan proporsi sepeda berhiasan besar.

```
lebar lajur   = 0,8 x 0,6 + 0,2 x 2,0 + 0,3 = 0,48 + 0,40 + 0,30 = 1,18 m
jumlah lajur  n = lantai dari (lebar jalan - 1,0) / 1,18
kapasitas     = n x 60 x 1,5 / 3,0 = n x 30 sepeda per menit
```

Sebagai contoh, Jl. Cipto Mangun Kusumo dengan lebar 4 m memiliki n = lantai dari 3 / 1,18 = lantai dari 2,54 = 2, sehingga kapasitasnya 2 x 30 = 60. Jl. Lawu dengan lebar 17 m memiliki n = lantai dari 16 / 1,18 = lantai dari 13,56 = 13, sehingga kapasitasnya 13 x 30 = 390.

| Ruas | Lebar | Jumlah lajur | Kapasitas |
| :---- | :---- | :---- | :---- |
| 0 ke 1 sampai 4 ke 5 | 18 m | 14 | 420 |
| 5 ke 6 (Jl. Nyi Ageng Karang) | 6 m | 4 | 120 |
| 1 ke 14 dan 14 ke 15 | 4,3 m | 2 | 60 |
| 15 ke 6, 6 ke 7, 7 ke 8 (Jl. Lawu) | 17 m | 13 | 390 |
| 1 ke 17 sampai 19 ke 7 | 12,4 m | 9 | 270 |
| 8 ke 9, 8 ke 16, 16 ke 9 | 6 m | 4 | 120 |
| 9 ke 10 sampai 12 ke 13 (Jl. Cipto Mangun Kusumo dan ruas menuju stadion) | 4 m | 2 | 60 |

### 3.4 Event dinamis

Pada step 1, kapasitas edge (7, 8) di Jl. Lawu turun dari 390 menjadi 30 sepeda per menit. Penurunan ini mewakili peserta yang berhenti tampil di depan panggung kehormatan. Zona atraksi selebar 6 m memuat lantai dari 6 / 1,18 = lantai dari 5,08 = 5 posisi. Setiap rombongan berhenti 10 detik sehingga kapasitasnya 5 x 60 / 10 = 30 sepeda per menit. Atraksi menurunkan Maximum Flow apabila kapasitas ini lebih kecil daripada Maximum Flow sebelum event, yaitu 60.

## 4. Algoritma

| Algoritma | Berkas | Cara kerja singkat | Penanganan event |
| :---- | :---- | :---- | :---- |
| Ford-Fulkerson (Edmonds-Karp) | `algorithms/maxflow/ford_fulkerson.py` | Mencari jalur augmentasi terpendek dengan BFS pada graf residual, lalu mengalirkan sebesar bottleneck jalur | Membangun ulang graf residual dari nol (rekomputasi) |
| Dinic | `algorithms/maxflow/dinic.py` | BFS membentuk level graph, lalu DFS dengan pointer iter mengalirkan blocking flow pada setiap fase | Melanjutkan flow lama dan memperbaiki aliran pada ruas yang berubah (inkremental) |

Kedua algoritma terdaftar pada `AlgorithmRegistry` dengan kunci `ford_fulkerson` dan `dinic`. Alias `maxflow` mengarah ke Dinic. Min-cut dihitung dari himpunan node yang masih terjangkau dari source pada graf residual akhir sehingga nilainya dapat dibandingkan langsung dengan nilai Maximum Flow.

Berkas `push_relabel.py` pada repositori masih kosong. Push-Relabel tidak diimplementasikan karena algoritma ini umumnya unggul pada graf padat, sedangkan graf kasus ini memiliki 20 node dan 22 edge sehingga tergolong jarang. Perbandingan Ford-Fulkerson dengan Dinic lebih relevan untuk kasus ini.

## 5. Cara Menjalankan dari Awal

Prasyarat: Python 3.12 dan Git. Setiap perintah dijalankan satu per satu pada terminal.

**Langkah 1.** Mengunduh repositori.

```
git clone https://github.com/iqbalnsola/Kasus17-Karnaval-Sepeda-Maximum-FLOW-KELAS-D-097-111-113-114.git
```

Keluaran: folder repositori terbentuk.

**Langkah 2.** Masuk ke folder proyek. Perintah pada langkah berikutnya dijalankan dari folder ini.

```
cd Kasus17-Karnaval-Sepeda-Maximum-FLOW-KELAS-D-097-111-113-114
```

**Langkah 3.** Memasang dependensi (networkx, pyyaml, pandas, openpyxl, pytest, matplotlib).

```
pip install -r requirements.txt
```

Keluaran: pesan `Successfully installed ...`.

**Langkah 4.** Menjalankan seluruh tes otomatis.

```
python -m pytest -q
```

Keluaran: `397 passed`.

**Langkah 5.** Menjalankan Ford-Fulkerson dan Dinic pada kasus 17 beserta 3 eksperimen benchmark.

```
python -m scripts.run_maxflow
```

Perintah dijalankan dari folder utama repositori dengan `python -m`. Pemanggilan langsung `python scripts/run_maxflow.py` menghasilkan galat `ModuleNotFoundError: algorithms`. Keluaran pada terminal:

```
[SEBELUM EVENT] max-flow = 60 sepeda/menit | min-cut = 60 (sama: True) | augmentasi = 1
  min-cut edges   : [[9, 10]]
[SESUDAH EVENT] edge 7->8: kapasitas 390 -> 30
  max-flow = 30 (turun 30 = 50.0%) | min-cut = 30 (sama: True)
  min-cut edges   : [[7, 8]]
[CEK] Ford-Fulkerson == Dinic (sebelum & sesudah event): True
```

Berkas yang dihasilkan pada folder `output/`:

| File | Isi |
| :---- | :---- |
| `maxflow_case_17_karnaval_sepeda_dinic_sebelum.png` | Graf dengan label flow/capacity sebelum event, ruas jenuh diberi warna berbeda |
| `maxflow_case_17_karnaval_sepeda_dinic_sesudah_event1.png` | Graf setelah event Jl. Lawu |
| `maxflow_case_17_karnaval_sepeda_dinic.json` | Hasil Max-Flow dalam format JSON |
| `benchmark_maxflow.md` dan `benchmark_exp*.csv` | Tabel 3 eksperimen benchmark |

Opsi: `python -m scripts.run_maxflow -a ford_fulkerson` memilih algoritma untuk PNG dan JSON, dan `python -m scripts.run_maxflow --no-benchmark` melewati benchmark.

## 6. Hasil Ringkas

| Kondisi | Max-flow (sepeda per menit) | Min-cut |
| :---- | :---- | :---- |
| Normal | 60 | Edge 9 ke 10 (Jl. Cipto Mangun Kusumo). Ruas 10 ke 11, 11 ke 12, dan 12 ke 13 juga berkapasitas 60 |
| Setelah atraksi di Jl. Lawu | 30 | Edge 7 ke 8 (Jl. Lawu) |

Sebelum event, bottleneck berada pada ruas akhir yang sempit (sekitar 4 m) menuju stadion. Setelah event, bottleneck berpindah ke Jl. Lawu karena atraksi menurunkan kapasitas ruas tersebut menjadi 30, lebih kecil daripada 60.

## 7. Eksperimen dan Analisis

Angka waktu bergantung pada komputer dan dapat berubah pada setiap eksekusi. Angka berikut berasal dari `output/benchmark_maxflow.md`.

**Eksperimen 1: kasus riil (20 node, 22 edge)**

| Algoritma | Max-flow | Augmentasi | Waktu (ms) |
| :---- | :---- | :---- | :---- |
| Ford-Fulkerson | 60 | 1 | 0,2439 |
| Dinic | 60 | 1 | 0,2666 |

**Eksperimen 2: skalabilitas ukuran graf (graf acak, rata-rata 3 seed)**

| Simpul | Edge | FF (ms) | Dinic (ms) | Rasio FF/Dinic | Flow sama |
| :---- | :---- | :---- | :---- | :---- | :---- |
| 20 | 80 | 0,821 | 0,83 | 0,99 | Ya |
| 50 | 200 | 1,921 | 1,986 | 0,97 | Ya |
| 100 | 400 | 2,134 | 2,664 | 0,80 | Ya |
| 200 | 800 | 4,415 | 5,147 | 0,86 | Ya |
| 400 | 1600 | 16,498 | 15,781 | 1,05 | Ya |
| 800 | 3200 | 33,516 | 34,795 | 0,96 | Ya |

**Eksperimen 3: event Jl. Lawu**

| Algoritma | Strategi | Flow sebelum | Flow sesudah | Augmentasi event | Waktu event (ms) |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Ford-Fulkerson | Rekomputasi dari nol | 60 | 30 | 1 | 0,1828 |
| Dinic | Rekomputasi dari nol | 60 | 30 | 1 | 0,1901 |
| Dinic | Inkremental | 60 | 30 | 0 | 0,0809 |

Pada graf 400 node dengan 30 percobaan event acak, Dinic inkremental memerlukan 1,269 ms dan rekomputasi dari nol memerlukan 17,449 ms. Hasil inkremental sama dengan optimum global pada 30 dari 30 percobaan.

**Analisis kritis**

1. Pada graf riil yang kecil, kedua algoritma menghasilkan flow yang sama dengan 1 augmentasi sehingga perbedaan cara kerja belum terlihat.
2. Pada graf acak 20 sampai 800 node, Dinic tidak lebih cepat daripada Ford-Fulkerson (rasio waktu 0,80 sampai 1,05). Pada graf sejarang dan sekecil ini, biaya pembentukan level graph diperkirakan sebanding dengan penghematan augmentasi.
3. Keunggulan Dinic muncul pada penanganan event. Strategi inkremental melanjutkan flow lama dan memperbaiki aliran pada ruas yang berubah sehingga hasilnya tetap optimum global tanpa menghitung ulang seluruh graf.

## 8. Alur Pipeline Input-Proses-Output

```mermaid
flowchart LR
  subgraph INPUT
    R[ekstrak_rute.py dengan Valhalla dan OSM] --> A[node_rute.csv dan jalur_rute.csv]
    A --> B[case_17_karnaval_sepeda.yaml]
    C[Rumus kapasitas pada justifikasi_kapasitas.md] --> B
  end
  subgraph PROSES
    B --> D[ScenarioLoader dan SpatialGraphModel]
    D --> E[FordFulkerson atau Dinic]
    E --> F[Event DYNAMIC_EDGE_CAPACITY pada Jl. Lawu]
    F --> E
  end
  subgraph OUTPUT
    E --> G[Max-flow, min-cut, jumlah augmentasi, waktu]
    E --> H[PNG graf sebelum dan sesudah event]
    E --> I[JSON hasil dan tabel benchmark]
  end
```

Berkas gambar: `docs/diagram/pipeline_ipo.png`

## 9. Struktur Folder

```
algorithms/maxflow/   Ford-Fulkerson dan Dinic
cases/scenarios/      skenario YAML (kasus 17: case_17_karnaval_sepeda.yaml)
core/                 model graf dan simulation runner
data/rute_maps/       data rute dari Valhalla (CSV dan peta HTML)
docs/                 bukti isu, diagram, justifikasi kapasitas, dokumen kasus
scripts/              run_maxflow, benchmark, visualisasi, ekstrak_rute
tests/                tes otomatis (pytest)
output/               hasil simulasi dan benchmark
```

## 10. Batasan

1. Lebar jalan diukur kasar dari Google Maps dan sebagian ruas berupa asumsi.
2. Lebar hiasan, proporsi hiasan besar, kecepatan, jarak antar sepeda, lebar zona atraksi, dan lama henti atraksi adalah asumsi karena berita tidak menyediakannya.
3. Pemetaan nama jalan Palur-Karanganyar dan Raya Papahan ke ruas tanpa nama pada CSV adalah asumsi.
4. Kapasitas merupakan batas atas fisik jalan. Berita melaporkan acara berjalan lancar sehingga model tidak merekonstruksi kemacetan.
5. Rute berasal dari routing pejalan kaki pada data OpenStreetMap sehingga rute ini berbeda dari rute resmi panitia.
6. Model statis per edge sehingga tidak merepresentasikan antrean, perbedaan kecepatan anak dan dewasa, kendaraan pengiring, atau keberangkatan bertahap.
7. Model memuat satu event.
8. `jalur_rute.csv` tidak konsisten dengan `node_rute.csv` pada langkah awal Rute 2 dan Rute 3. Model memakai `node_rute.csv` yang sesuai dengan jumlah titik pada `peta_rute.html`.

## 11. Pengembangan Lanjutan

1. Pengukuran lebar jalan dan lebar hiasan secara langsung di lapangan.
2. Penambahan event lain, misalnya penutupan ruas dan keberangkatan bertahap.
3. Implementasi Push-Relabel untuk perbandingan pada graf yang lebih padat.
4. Integrasi data real-time, misalnya posisi peserta dari GPS, untuk memperbarui kapasitas secara langsung.

## Lampiran

### Daftar node

| ID | Label |
| :---- | :---- |
| 0 | Alun-alun Karanganyar (Source) |
| 1 | Belokan pertama (percabangan 3 rute) |
| 2 | R1 belok kanan |
| 3 | R1 belok kanan (Dinas Pendidikan-Samanhudi) |
| 4 | R1 belok kiri (Mie Plus-Plus) |
| 5 | R1 Jl. Nyi Ageng Karang |
| 6 | Masuk Jl. Lawu (R1 dan R2 bertemu) |
| 7 | Jl. Lawu, R3 bergabung (3 rute) |
| 8 | Ujung Jl. Lawu (percabangan) |
| 9 | Awal Jl. Cipto Mangun Kusumo |
| 10 | Cipto Mangun Kusumo belok kiri |
| 11 | Menuju stadion belok kanan |
| 12 | Gerbang stadion belok kanan |
| 13 | Stadion R.M. Said (Sink) |
| 14 | R2 belok kanan |
| 15 | R2 masuk Jl. Lawu bagian barat |
| 16 | R2 Jl. Tentara Pelajar |
| 17 | R3 belok kiri |
| 18 | R3 keep right di fork |
| 19 | R3 Jl. Sukoharjo-Karanganyar |

### Daftar edge

| Dari | Ke | Panjang (m) | Kapasitas |
| :---- | :---- | :---- | :---- |
| 0 | 1 | 76 | 420 |
| 1 | 2 | 86 | 420 |
| 2 | 3 | 440 | 420 |
| 3 | 4 | 36 | 420 |
| 4 | 5 | 656 | 420 |
| 5 | 6 | 50 | 120 |
| 1 | 14 | 160 | 60 |
| 14 | 15 | 331 | 60 |
| 15 | 6 | 790 | 390 |
| 1 | 17 | 130 | 270 |
| 17 | 18 | 345 | 270 |
| 18 | 19 | 1066 | 270 |
| 19 | 7 | 99 | 270 |
| 6 | 7 | 320 | 390 |
| 7 | 8 | 510 | 390 |
| 8 | 9 | 113 | 120 |
| 8 | 16 | 99 | 120 |
| 16 | 9 | 136 | 120 |
| 9 | 10 | 71 | 60 |
| 10 | 11 | 218 | 60 |
| 11 | 12 | 38 | 60 |
| 12 | 13 | 104 | 60 |