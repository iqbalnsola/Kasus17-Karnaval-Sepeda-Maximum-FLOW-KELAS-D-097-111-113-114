# Bukti Isu Nyata: Kasus 17 Karnaval Sepeda Hias Karanganyar

## Sumber berita

| Item | Isi |
|---|---|
| Media | Solopos / Espos.id |
| Link | https://solopos.espos.id/ada-kupu-kupu-raksasa-hingga-tokoh-wayang-di-karnaval-sepeda-hias-karanganyar-1716284 |
| Tanggal kejadian | Jumat, 18 Agustus 2023 (HUT ke-78 Kemerdekaan RI) |
| Screenshot | `berita_solopos_karnaval.png` (di folder yang sama) |

## Fakta yang bersumber dari berita

| Fakta | Dipakai di model sebagai |
|---|---|
| Sekitar 1.500 peserta dari OPD, BUMD, sekolah, dan masyarakat umum (keterangan Ketua Panitia) | Total demand aliran |
| Peserta berkumpul di Alun-alun sejak 13.30 WIB, karnaval dibuka 14.30 WIB | Source graf: Alun-alun |
| Rute melewati Jl. Lawu menuju panggung kehormatan di depan Rumah Dinas Bupati, finis di Stadion R.M. Said | Simpul source dan sink, ruas Lawu 7→8 |
| Peserta menampilkan atraksi di depan Bupati dan jajaran Forkopimda di panggung kehormatan | **Fokus 2:** event `DYNAMIC_EDGE_CAPACITY` di Jl. Lawu |
| Hiasan sepeda antara lain miniatur tokoh wayang Gatotkaca, kapal, dan kupu-kupu raksasa | **Fokus 1:** hiasan besar mempersempit lebar efektif jalan |
| Warga menonton di pinggir jalan protokol di tengah terik matahari | Pengurangan lebar efektif oleh penonton (W_penonton) |
| Panitia membatasi peserta sekolah karena tahun sebelumnya acara baru selesai menjelang magrib | Indikasi bahwa waktu tempuh rombongan menjadi perhatian panitia |

## Yang TIDAK ada di berita (asumsi model)

| Hal | Status |
|---|---|
| Ukuran atau lebar hiasan | Asumsi (w_hias = 2,0 m, proporsi 20%) |
| Lama peserta berhenti saat atraksi | Asumsi (t_stop = 10 detik) |
| Penonton berdiri di badan jalan (bukan hanya di pinggir) | Asumsi |
| Terjadinya kemacetan | Tidak dilaporkan. Panitia menyebut acara berjalan lancar. |

Karena berita melaporkan acara berjalan lancar, model dalam proyek ini dibaca sebagai **perhitungan kapasitas
potensial** jalan rute karnaval, bukan rekonstruksi kemacetan yang benar-benar terjadi. Rincian parameter dan
sensitivitas ada di `docs/justifikasi_kapasitas.md`.
