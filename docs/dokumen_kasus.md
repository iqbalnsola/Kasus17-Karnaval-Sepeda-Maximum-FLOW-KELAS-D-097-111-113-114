# Kasus Nyata 17: Karnaval Sepeda Hias Karanganyar

## 1. Identitas kasus

Kasus ini membahas kapasitas aliran peserta pada karnaval sepeda hias HUT RI ke-78 di Karanganyar dan titik yang membatasi aliran tersebut.

| Aspek | Isi |
| :---- | :---- |
| Tempat | Alun-alun Karanganyar, melewati Jl. Lawu ke panggung kehormatan di depan Rumah Dinas Bupati, dan finish di Stadion R.M. Said. |
| Waktu | Jumat, 18 Agustus 2023. Peserta kumpul 13.30 WIB dan karnaval dibuka pada 14.30 WIB. |
| Objek | Karnaval sepeda hias: kupu-kupu raksasa, kapal, dan miniatur tokoh wayang seperti Gatotkaca. |
| Subjek | Sekitar 1.500 peserta dari OPD, BUMD, sekolah, dan masyarakat umum. |
| Sumber | https://solopos.espos.id/ada-kupu-kupu-raksasa-hingga-tokoh-wayang-di-karnaval-sepeda-hias-karanganyar-1716284 |

## 2. Kronologi

Pada Jumat, 18 Agustus 2023, peserta berkumpul di Alun-alun Karanganyar sejak pukul 13.30 WIB dan membentuk barisan per kelompok. Sekda Timotius Suryadi membuka karnaval pukul 14.30 WIB, lalu sekitar 1.500 pesepeda dari OPD, BUMD, sekolah, dan masyarakat umum mengayuh lewat Jl. Lawu.

Peserta tampil dengan atraksi di depan panggung kehormatan di Rumah Dinas Bupati, dengan hiasan seperti kupu-kupu raksasa, kapal, dan miniatur Gatotkaca. Warga menonton di pinggir jalan protokol di tengah terik matahari. Rute berakhir di Stadion R.M. Said.

Ketua panitia menyebut acara berjalan lancar. Panitia membatasi peserta sekolah karena tahun sebelumnya acara baru selesai menjelang magrib.

## 3. Analisis Akar Masalah (fishbone)

Diagram: [fishbone](https://drive.google.com/file/d/1pGVHtH996nud30AKO8mSTY5RxIopZkMI/view). Berkas di repositori: `docs/diagram/fishbone_kasus_17_karnaval_sepeda_terbaru.drawio`.

| Kategori | Penyebab | Status |
| :---- | :---- | :---- |
| Man | Volume peserta sekitar 1.500 orang | Bersumber dari berita |
| Man | Penonton berdiri di badan Jl. Lawu dan mengurangi lebar efektif jalan | Asumsi, berita menyebut warga menonton di pinggir jalan |
| Man | Perbedaan kecepatan kayuh anak dan dewasa | Asumsi |
| Machine dan Material | **Fokus 1:** hiasan berukuran besar seperti kupu-kupu raksasa dan kapal | Bersumber dari berita |
| Machine dan Material | Kendaraan pengiring yang berjalan lambat | Asumsi |
| Method | **Fokus 2:** titik atraksi di depan panggung kehormatan | Bersumber dari berita |
| Method | Pelepasan peserta tanpa jeda antar kelompok | Asumsi, berita menyebut peserta membentuk barisan per kelompok |
| Method | Tidak ada jalur bypass | Asumsi |
| Environment | Terik matahari | Bersumber dari berita |
| Environment | Gerbang Stadion R.M. Said lebih sempit daripada jalan protokol | Asumsi |
| Environment | Tidak ada barikade pemisah peserta dan penonton | Asumsi |

Dua penyebab bertanda Fokus dipilih untuk dimodelkan karena keduanya bersumber dari berita dan berhubungan langsung dengan kapasitas jalan. Fokus 1 menentukan kapasitas setiap edge karena hiasan besar mempersempit lebar efektif jalan. Fokus 2 dimodelkan sebagai event dinamis pada Jl. Lawu karena peserta berhenti tampil sehingga kapasitas efektif ruas tersebut turun.

Ketua panitia menilai acara berjalan lancar. Kemacetan aliran pada laporan ini merupakan skenario pemodelan dan tidak dilaporkan terjadi pada kejadian sebenarnya.

## 4. Pengumpulan data

### 4.1 Sumber dan metode

Rute karnaval dimodelkan dari tiga alternatif rute antara dua titik, yaitu Alun-alun Karanganyar (-7.594776, 110.939914) sebagai titik asal dan Stadion R.M. Said (-7.596743, 110.959580) sebagai titik tujuan. Rute dihitung dengan layanan routing Valhalla berbasis data OpenStreetMap memakai mode pedestrian, dan setiap rute dipaksa melewati titik singgah yang berbeda agar menghasilkan jalur alternatif. Skrip yang dipakai adalah `scripts/ekstrak_rute.py`. Skrip membagi rute menjadi titik pada setiap belokan dan pada setiap interval sekitar 100 m, lalu menyimpannya pada `data/rute_maps/node_rute.csv` dan `data/rute_maps/peta_rute.html`.

| Rute | Panjang | Jumlah titik |
| :---- | :---- | :---- |
| Rute 1 | 2.716,6 m | 30 |
| Rute 2 | 2.807,8 m | 31 |
| Rute 3 | 2.792,9 m | 29 |

Ketiga rute memuat 90 titik. Titik belokan dan titik tujuan dipakai sebagai node, titik interval tidak dipakai, dan titik yang berimpit antar rute digabung pada bagian 5.1 sehingga graf akhir memuat 20 node.

### 4.2 Lebar jalan

Lebar jalan diukur secara manual dari Google Maps sehingga nilainya kasar.

| Jalan | Lebar |
| :---- | :---- |
| Raya Papahan | sekitar 4,3 m |
| Palur-Karanganyar | sekitar 18 m |
| Jl. Lawu | sekitar 17 m |
| Sukoharjo-Karanganyar | sekitar 12,4 m |
| Dr. Cipto Mangunkusumo | sekitar 4 m |

Ruas tanpa nama pada CSV dipetakan ke nama jalan tersebut secara asumsi. Ruas yang belum terukur memakai nilai asumsi 6 m untuk Jl. Nyi Ageng Karang dan konektor, serta 4 m untuk ruas menuju gerbang stadion. Pemetaan lengkap ada pada `docs/justifikasi_kapasitas.md`.

### 4.3 Parameter kapasitas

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

## 5. Pemodelan graf

Istilah yang dipakai pada pemodelan:

1. Jaringan aliran adalah graf berarah G = (V, E) dengan setiap edge (u,v) memiliki kapasitas c(u,v), yaitu jumlah aliran maksimum yang dapat melewati edge tersebut. Pada kasus ini aliran adalah sepeda peserta karnaval dan satuan kapasitas adalah sepeda per menit.
2. Source adalah node asal aliran dan sink adalah node tujuan aliran.
3. Maximum flow adalah nilai aliran terbesar dari source ke sink yang memenuhi kapasitas setiap edge.
4. Cut adalah pembagian node menjadi himpunan S yang memuat source dan himpunan T yang memuat sink. Kapasitas cut adalah jumlah kapasitas edge dari S ke T. Min cut adalah cut dengan kapasitas terkecil dan nilainya sama dengan Maximum Flow.
5. Bottleneck adalah edge yang termasuk min cut. Penambahan kapasitas pada edge di luar min cut tidak menaikkan Maximum Flow.

### 5.1 Penyusunan graf dari tiga rute

Graf dibangun dari `node_rute.csv` yang memuat 90 titik (30, 31, dan 29 titik pada ketiga rute). Titik belokan dan titik tujuan dipakai sebagai node, sedangkan titik interval tidak dipakai. Titik yang berjarak 25 m atau kurang dianggap berada pada lokasi yang sama dan digabung menjadi satu node. Ruas jalan yang dilewati lebih dari satu rute memakai edge yang sama sehingga kapasitas satu jalan tidak terhitung lebih dari sekali. Hasilnya adalah graf berarah tanpa siklus dengan 20 node dan 22 edge serta 6 jalur dari source ke sink. Source adalah node 0 (Alun-alun Karanganyar) dan sink adalah node 13 (Stadion R.M. Said). Bobot edge adalah panjang ruas dalam meter dan kapasitas edge dalam sepeda per menit. Graf memenuhi syarat minimal 20 node.

### 5.2 Struktur ruas pada graf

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

### 5.3 Kapasitas edge

Kapasitas dihitung dari jumlah lajur sepeda yang muat pada lebar jalan. Lebar satu lajur memperhitungkan proporsi sepeda berhiasan besar (Fokus 1).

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

### 5.4 Event dinamis

Pada step 1, kapasitas edge (7, 8) pada Jl. Lawu turun dari 390 menjadi 30 sepeda per menit (Fokus 2). Penurunan ini mewakili peserta yang berhenti tampil di depan panggung kehormatan. Zona atraksi selebar 6 m memuat lantai dari 6 / 1,18 = lantai dari 5,08 = 5 posisi dan setiap rombongan berhenti 10 detik sehingga kapasitasnya 5 x 60 / 10 = 30 sepeda per menit. Atraksi menurunkan Maximum Flow apabila kapasitas ini lebih kecil daripada Maximum Flow sebelum event, yaitu 60.

### 5.5 Berkas model

| Berkas | Isi |
| :---- | :---- |
| `cases/scenarios/case_17_karnaval_sepeda.yaml` | Graf 20 node, 22 edge, dan event |
| `docs/justifikasi_kapasitas.md` | Rumus, parameter, dan analisis sensitivitas |
| `scripts/run_maxflow.py` | Runner, PNG, JSON, dan benchmark |

## 6. Algoritma yang dipakai

Dua algoritma dibandingkan pada kasus ini, yaitu Ford-Fulkerson dengan pencarian jalur menggunakan BFS (Edmonds-Karp) sebagai baseline dan Dinic sebagai pembanding. Keduanya menentukan jumlah sepeda per menit terbesar yang dapat mengalir dari Alun-alun ke stadion dengan memenuhi kapasitas setiap ruas jalan. Pemilihan satu jalur lalu pengiriman aliran sebesar kapasitas terkecil jalur tersebut dapat menghasilkan aliran di bawah nilai maksimum, karena jalur yang dipilih pertama dapat menghabiskan kapasitas ruas yang diperlukan jalur lain. Ford-Fulkerson dan Dinic mengatasi hal ini dengan graf residual yang dijelaskan pada bagian 6.1.

### 6.1 Konsep dasar

Aliran pada sebuah edge (u, v), yang ditulis f(u, v), adalah jumlah sepeda per menit yang dialirkan melalui edge tersebut. Nilainya tidak negatif dan tidak melebihi kapasitas c(u, v). Pada setiap node selain source dan sink, jumlah aliran masuk sama dengan jumlah aliran keluar karena peserta tidak tertahan dan tidak hilang pada node tersebut.

Sisa kapasitas pada sebuah edge disebut kapasitas residual dan dihitung dari kapasitas edge dikurangi aliran yang sudah melaluinya, yaitu c(u, v) - f(u, v). Sebagai contoh, edge berkapasitas 18 yang sudah dialiri 2 sepeda per menit memiliki kapasitas residual 18 - 2 = 16. Setiap edge (u, v) yang sudah dialiri memiliki edge balik (v, u) dengan kapasitas residual sebesar aliran pada (u, v). Edge balik memungkinkan sebagian aliran yang sudah dikirim melalui (u, v) dibatalkan dan dialihkan ke jalur lain, sehingga jalur yang sudah dipilih dapat diperbaiki pada langkah berikutnya. Graf residual terdiri atas semua edge asli dan edge balik yang kapasitas residualnya lebih dari 0.

Augmenting path adalah jalur dari source ke sink pada graf residual yang seluruh edge-nya memiliki kapasitas residual lebih dari 0. Jumlah aliran terbesar yang dapat ditambahkan melalui jalur tersebut ditentukan oleh edge dengan kapasitas residual terkecil, dan nilai ini disebut nilai bottleneck jalur. Nilai bottleneck jalur dibedakan dari bottleneck pada min cut yang didefinisikan pada bagian 5. Penambahan aliran sebesar nilai bottleneck jalur disebut augmentasi.

Kedua algoritma melakukan augmentasi berulang sampai tidak ada lagi augmenting path. Pada saat itu, kumpulan node yang masih dapat dicapai dari source pada graf residual membentuk himpunan S dari sebuah cut, dan kapasitas cut tersebut sama dengan total aliran yang sudah dikirim. Berdasarkan teorema max-flow min-cut, total aliran itu adalah Maximum Flow dan edge yang menghubungkan S dengan T adalah min cut.

Kedua algoritma memakai dua cara menelusuri graf. BFS (breadth-first search) mengunjungi node berdasarkan jumlah edge dari node awal, dimulai dari node yang berjarak satu edge, kemudian dua edge, dan seterusnya sehingga jalur pertama yang ditemukan menuju suatu node memiliki jumlah edge paling sedikit. DFS (depth-first search) menelusuri satu jalur sedalam mungkin sebelum kembali dan mencoba jalur lain. Kompleksitas waktu ditulis dengan notasi O(...), yaitu batas atas jumlah operasi pada kasus terburuk, dengan V sebagai jumlah node dan E sebagai jumlah edge. Notasi ini menyatakan batas jumlah operasi, sedangkan lama eksekusi diukur terpisah pada implementasi.

### 6.2 Ford-Fulkerson (Edmonds-Karp)

Ford-Fulkerson adalah metode yang mengulang pencarian augmenting path dan augmentasi, dengan cara pemilihan jalur yang bebas ditentukan. Edmonds-Karp adalah Ford-Fulkerson yang memilih jalur dengan BFS sehingga setiap augmenting path yang dipakai memiliki jumlah edge paling sedikit.

Algoritma dimulai dengan aliran 0 pada semua edge sehingga graf residual sama dengan graf asli. Pada setiap iterasi, BFS dijalankan dari source pada graf residual. Jika sink tidak dapat dicapai, algoritma berhenti. Jika sink dapat dicapai, jalur hasil BFS ditelusuri dari sink kembali ke source untuk menentukan nilai bottleneck jalur. Kapasitas residual setiap edge pada jalur dikurangi sebesar nilai tersebut dan kapasitas residual edge baliknya ditambah sebesar nilai yang sama. Nilai bottleneck ditambahkan ke total aliran dan iterasi berikutnya dimulai.

Pada Ford-Fulkerson dengan pemilihan jalur sembarang, jumlah iterasi dapat bergantung pada besar kapasitas dan pada jumlah node dan edge. Pada Edmonds-Karp, jumlah augmentasi paling banyak O(V x E), dan setiap augmentasi memerlukan satu BFS dengan operasi sebanyak E. Kompleksitas totalnya adalah O(V x E^2). Pada graf kasus ini V = 20 dan E = 22 sehingga batas atasnya 20 x 22^2 = 20 x 484 = 9.680 operasi. Angka ini merupakan batas kasus terburuk. Jumlah iterasi yang sebenarnya diukur pada implementasi.

### 6.3 Dinic

Dinic memproses aliran per fase. Setiap fase terdiri atas dua tahap, yaitu pembentukan level graph dan pencarian blocking flow.

Level graph dibentuk dengan BFS dari source pada graf residual. Setiap node diberi level, yaitu jumlah edge terkecil dari source ke node tersebut. Level graph memuat edge dari node berlevel k ke node berlevel k + 1 yang kapasitas residualnya lebih dari 0. Edge antar node berlevel sama dan edge menuju level yang lebih kecil tidak dipakai pada fase tersebut. Jika sink tidak mendapat level, algoritma berhenti.

Blocking flow adalah aliran pada level graph yang membuat setiap jalur dari source ke sink pada level graph memuat paling sedikit satu edge yang sudah penuh. Pencarian blocking flow memakai DFS yang mengirim aliran sebanyak mungkin melalui satu jalur, kemudian melanjutkan ke jalur lain sampai tidak ada jalur tersisa pada level graph. Implementasi memakai pointer iter pada setiap node agar edge yang sudah buntu atau penuh tidak diperiksa ulang dalam fase yang sama. Sesudah itu graf residual diperbarui dan fase berikutnya dimulai dengan BFS baru.

Pada setiap fase, jumlah edge pada jalur terpendek dari source ke sink bertambah paling sedikit satu sehingga jumlah fase paling banyak V - 1. Pencarian blocking flow pada satu fase memerlukan O(V x E) operasi sehingga kompleksitas totalnya O(V^2 x E). Untuk V = 20 dan E = 22, batas atasnya 20^2 x 22 = 400 x 22 = 8.800 operasi.

Perbedaan utama dengan Edmonds-Karp terletak pada jumlah BFS. Edmonds-Karp menjalankan satu BFS untuk setiap jalur, sedangkan Dinic menjalankan satu BFS untuk setiap fase dan fase tersebut dapat mengirim aliran melalui beberapa jalur sekaligus. Batas atas kedua algoritma pada graf ini hampir sama, yaitu 9.680 dan 8.800 operasi, sehingga perbandingan dilakukan pada jumlah augmenting path, jumlah fase, dan waktu hasil pengukuran.

### 6.4 Contoh perhitungan pada graf kecil

Untuk memperlihatkan jalannya kedua algoritma, digunakan graf lima node yang terpisah dari graf kasus sehingga seluruh langkahnya dapat dihitung secara manual. Node 0 adalah source dan node 4 adalah sink. Kapasitas edge (1, 3) dibuat kecil, yaitu 2, agar edge tersebut menjadi penghambat pada jalur pertama.

| Edge | Kapasitas |
| :---- | :---- |
| (0, 1) | 18 |
| (0, 2) | 8 |
| (1, 3) | 2 |
| (2, 3) | 14 |
| (1, 2) | 5 |
| (3, 4) | 22 |

Pada Edmonds-Karp, BFS pertama menemukan jalur 0, 1, 3, 4 yang terdiri atas tiga edge. Nilai bottleneck jalur ini adalah min(18, 2, 22) = 2. Sesudah augmentasi, kapasitas residual edge (0, 1) menjadi 18 - 2 = 16, edge (1, 3) menjadi 2 - 2 = 0, dan edge (3, 4) menjadi 22 - 2 = 20, sedangkan edge balik (1, 0), (3, 1), dan (4, 3) masing-masing bernilai 2. Total aliran pada tahap ini adalah 2. BFS kedua tidak dapat melewati edge (1, 3) dan menemukan jalur 0, 2, 3, 4 dengan nilai bottleneck min(8, 14, 20) = 8. Kapasitas residual edge (0, 2) menjadi 0, edge (2, 3) menjadi 14 - 8 = 6, dan edge (3, 4) menjadi 20 - 8 = 12 sehingga total aliran menjadi 2 + 8 = 10. BFS ketiga menemukan jalur 0, 1, 2, 3, 4 yang terdiri atas empat edge dengan nilai bottleneck min(16, 5, 6, 12) = 5. Kapasitas residual edge (0, 1) menjadi 16 - 5 = 11, edge (1, 2) menjadi 0, edge (2, 3) menjadi 6 - 5 = 1, dan edge (3, 4) menjadi 12 - 5 = 7, sedangkan total aliran menjadi 10 + 5 = 15. BFS keempat hanya mencapai node 1 karena edge (1, 2) dan (1, 3) bernilai 0 sehingga sink tidak dapat dicapai dan algoritma berhenti. Himpunan S adalah {0, 1} dan edge dari S ke T adalah (0, 2) = 8, (1, 3) = 2, dan (1, 2) = 5. Jumlahnya adalah 8 + 2 + 5 = 15 dan sama dengan total aliran.

Pada Dinic, fase pertama membentuk level graph dengan node 0 pada level 0, node 1 dan node 2 pada level 1, node 3 pada level 2, dan node 4 pada level 3. Edge (1, 2) menghubungkan dua node yang sama-sama berlevel 1 sehingga tidak dipakai pada fase ini. Blocking flow mengirim 2 melalui jalur 0, 1, 3, 4 dan 8 melalui jalur 0, 2, 3, 4 sehingga total aliran menjadi 2 + 8 = 10. Fase ini selesai karena edge (1, 3) dan (0, 2) sudah penuh. Pada fase kedua, level graph dibentuk ulang. Edge (0, 1) memiliki kapasitas residual 18 - 2 = 16 sehingga node 1 berlevel 1, node 2 berlevel 2 melalui edge (1, 2), node 3 berlevel 3, dan node 4 berlevel 4. Jalur 0, 1, 2, 3, 4 memiliki nilai bottleneck min(16, 5, 6, 12) = 5 sehingga total aliran menjadi 10 + 5 = 15. BFS berikutnya tidak dapat mencapai sink dan Dinic berhenti setelah dua fase.

| Algoritma | Maximum Flow | Augmenting path atau fase | Jumlah BFS |
| :---- | :---- | :---- | :---- |
| Edmonds-Karp | 15 | 3 augmenting path | 4 |
| Dinic | 15 | 2 fase | 3 |

Kedua algoritma menghasilkan Maximum Flow yang sama, yaitu 15. Edmonds-Karp menjalankan 4 BFS, yaitu tiga untuk augmentasi dan satu untuk memastikan tidak ada jalur tersisa. Dinic menjalankan 3 BFS, yaitu dua untuk membentuk level graph pada setiap fase dan satu untuk memastikan sink tidak dapat dicapai lagi. Selisih ini terjadi karena Dinic mengirim aliran melalui jalur 0, 1, 3, 4 dan 0, 2, 3, 4 dalam satu fase, sedangkan Edmonds-Karp memprosesnya dalam dua iterasi terpisah.

### 6.5 Alasan pemilihan dan hasil perbandingan

Algoritma yang diimplementasikan adalah Ford-Fulkerson dan Dinic. Berkas `push_relabel.py` pada repositori masih kosong. Push-Relabel tidak mencari jalur lengkap dari source ke sink. Algoritma ini memindahkan kelebihan aliran antar node yang bertetangga berdasarkan label ketinggian node dan umumnya unggul pada graf padat. Graf kasus ini berukuran 20 node dan 22 edge sehingga jumlah edge hampir sama dengan jumlah node dan graf tergolong jarang. Keunggulan Push-Relabel pada graf ini kecil sehingga perbandingan Edmonds-Karp dengan Dinic lebih relevan.

Maximum Flow dihitung pada graf sebelum event dan sesudah event. Metrik pembanding yang dipakai adalah Maximum Flow, min-cut, jumlah augmenting path, dan waktu eksekusi. Angka waktu bergantung pada komputer dan dapat berubah pada setiap eksekusi.

Pada kasus riil, kedua algoritma menghasilkan Maximum Flow 60 sepeda per menit sebelum event dan 30 sepeda per menit sesudah event dengan min-cut yang sama, yaitu edge 9 ke 10 sebelum event dan edge 7 ke 8 sesudah event. Ruas 10 ke 11, 11 ke 12, dan 12 ke 13 juga berkapasitas 60 sehingga min-cut sebelum event tidak tunggal. Keduanya memerlukan 1 augmenting path sebelum event sehingga perbedaan cara kerja belum terlihat pada graf sekecil ini. Pada eksperimen skalabilitas dengan graf acak 20 sampai 800 node, hasil flow selalu sama dan Dinic tidak lebih cepat daripada Ford-Fulkerson dengan rasio waktu 0,80 sampai 1,05. Perbedaan terlihat pada penanganan event. Dinic inkremental melanjutkan flow lama dan tidak memerlukan augmenting path baru pada event Jl. Lawu, dengan waktu 0,0809 ms dibanding 0,1828 ms untuk rekomputasi Ford-Fulkerson. Pada graf 400 node dengan 30 percobaan event, Dinic inkremental memerlukan 1,269 ms dibanding 17,449 ms untuk rekomputasi dari nol dan hasilnya sama dengan optimum global pada 30 dari 30 percobaan. Angka lengkap ada pada `output/benchmark_maxflow.md`.

## 7. Keterbatasan

1. Lebar jalan diukur kasar dari Google Maps dan sebagian ruas berupa asumsi.
2. Lebar hiasan, proporsi hiasan besar, kecepatan, jarak antar sepeda, lebar zona atraksi, dan lama henti atraksi adalah asumsi karena berita tidak menyediakannya.
3. Pemetaan nama jalan Palur-Karanganyar dan Raya Papahan ke ruas tanpa nama pada CSV adalah asumsi.
4. Kapasitas merupakan batas atas fisik jalan. Berita melaporkan acara berjalan lancar sehingga model tidak merekonstruksi kemacetan.
5. Rute berasal dari routing pejalan kaki pada data OpenStreetMap sehingga rute ini berbeda dari rute resmi panitia.
6. Model statis per edge sehingga tidak merepresentasikan antrean, perbedaan kecepatan anak dan dewasa, kendaraan pengiring, atau keberangkatan bertahap.
7. Model memuat satu event.
8. Penggabungan titik memakai ambang 25 m sehingga persimpangan yang berdekatan dapat tergabung pada satu node. Panggung kehormatan tidak dimodelkan sebagai node tersendiri karena koordinatnya tidak tersedia.
9. Berkas `jalur_rute.csv` tidak konsisten dengan `node_rute.csv` pada langkah awal Rute 2 dan Rute 3. Model memakai `node_rute.csv` yang sesuai dengan jumlah titik pada `peta_rute.html`.

## 8. Lampiran

### 8.1 Daftar node

Kolom rute diturunkan dari struktur edge pada bagian 5.2.

| ID | Label | Rute yang melewati |
| :---- | :---- | :---- |
| 0 | Alun-alun Karanganyar (Source) | 1, 2, 3 |
| 1 | Belokan pertama (percabangan 3 rute) | 1, 2, 3 |
| 2 | R1 belok kanan | 1 |
| 3 | R1 belok kanan (Dinas Pendidikan-Samanhudi) | 1 |
| 4 | R1 belok kiri (Mie Plus-Plus) | 1 |
| 5 | R1 Jl. Nyi Ageng Karang | 1 |
| 6 | Masuk Jl. Lawu (R1 dan R2 bertemu) | 1, 2 |
| 7 | Jl. Lawu, R3 bergabung (3 rute) | 1, 2, 3 |
| 8 | Ujung Jl. Lawu (percabangan) | 1, 2, 3 |
| 9 | Awal Jl. Cipto Mangun Kusumo | 1, 2, 3 |
| 10 | Cipto Mangun Kusumo belok kiri | 1, 2, 3 |
| 11 | Menuju stadion belok kanan | 1, 2, 3 |
| 12 | Gerbang stadion belok kanan | 1, 2, 3 |
| 13 | Stadion R.M. Said (Sink) | 1, 2, 3 |
| 14 | R2 belok kanan | 2 |
| 15 | R2 masuk Jl. Lawu bagian barat | 2 |
| 16 | R2 Jl. Tentara Pelajar | 2 |
| 17 | R3 belok kiri | 3 |
| 18 | R3 keep right di fork | 3 |
| 19 | R3 Jl. Sukoharjo-Karanganyar | 3 |

### 8.2 Daftar edge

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