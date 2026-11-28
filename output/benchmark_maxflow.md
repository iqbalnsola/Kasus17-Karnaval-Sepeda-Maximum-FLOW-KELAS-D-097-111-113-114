## Eksperimen 1: kasus riil

| algoritma | simpul | edge | max_flow | augmentasi | waktu_ms |
|---|---|---|---|---|---|
| ford_fulkerson | 20 | 22 | 60.0 | 1 | 0.2439 |
| dinic | 20 | 22 | 60.0 | 1 | 0.2666 |

## Eksperimen 2: skalabilitas

| simpul | edge | FF_ms | Dinic_ms | FF_aug | Dinic_aug | speedup_FF/Dinic | flow_sama |
|---|---|---|---|---|---|---|---|
| 20 | 80 | 0.821 | 0.83 | 7.7 | 7.7 | 0.99 | True |
| 50 | 200 | 1.921 | 1.986 | 8.7 | 8.7 | 0.97 | True |
| 100 | 400 | 2.134 | 2.664 | 6 | 6 | 0.8 | True |
| 200 | 800 | 4.415 | 5.147 | 4 | 4 | 0.86 | True |
| 400 | 1600 | 16.498 | 15.781 | 9.3 | 9.3 | 1.05 | True |
| 800 | 3200 | 33.516 | 34.795 | 9.7 | 9.7 | 0.96 | True |

## Eksperimen 3a: event Jl. Lawu

| algoritma | strategi | flow_sebelum | flow_sesudah | augmentasi_event | waktu_event_ms | optimum_global | sama_dgn_optimum |
|---|---|---|---|---|---|---|---|
| ford_fulkerson | rekomputasi dari nol | 60.0 | 30.0 | 1 | 0.1828 | 30.0 | True |
| dinic | rekomputasi dari nol | 60.0 | 30.0 | 1 | 0.1901 | 30.0 | True |
| dinic | inkremental (lanjut flow lama) | 60.0 | 30.0 | 0 | 0.0809 | 30.0 | True |

## Eksperimen 3b: event pada graf besar

| simpul | percobaan_event | inkremental_ms | dari_nol_ms | hasil_sama_optimum |
|---|---|---|---|---|
| 400 | 30 | 1.269 | 17.449 | 30/30 |
