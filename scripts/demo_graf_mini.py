"""Demo Bagian 3 (Abstraksi Algoritma): Ford-Fulkerson vs Dinic pada graf mini S-A-B-T.

Graf yang sama dengan di slide presentasi:
    S->A 10, S->B 5, A->B 15, A->T 5, B->T 10   (max-flow = 15)

Jalankan dari folder utama repo:
    python -m scripts.demo_graf_mini
"""
import time

from algorithms.maxflow.dinic import Dinic
from algorithms.registry import AlgorithmRegistry
from core.graph_model import SpatialGraphModel

NAMA = {0: "S", 1: "A", 2: "B", 3: "T"}
S, A, B, T = 0, 1, 2, 3
EDGES = [(S, A, 10), (S, B, 5), (A, B, 15), (A, T, 5), (B, T, 10)]


def bangun_model():
    model = SpatialGraphModel()
    for i, nama in NAMA.items():
        model.add_spatial_node(i, label=nama, pos=(float(i), 0.0))
    for u, v, c in EDGES:
        model.add_weighted_edge(u, v, weight=1.0, capacity=c)
    return model


def jalur(path):
    return " -> ".join(NAMA[n] for n in path)


def garis(judul):
    print("\n" + "=" * 60 + f"\n {judul}\n" + "=" * 60)


def cetak_augmentasi(solver, mulai=0):
    for log in solver.delta_logs[mulai:]:
        if log["event_type"] == "AUGMENTING_PATH_FOUND":
            m = log["mutations"]
            print(f"   jalur {jalur(m['path']):<16} bottleneck = {m['bottleneck']:>4.0f}"
                  f"   total flow = {m['current_max_flow']:>4.0f}")


def cut_str(solver):
    return ", ".join(f"{NAMA[u]}->{NAMA[v]}" for u, v in solver.min_cut_edges)


# --- 1. Ford-Fulkerson -------------------------------------------------------
garis("1) FORD-FULKERSON (BFS, satu jalur per iterasi)")
ff = AlgorithmRegistry.create("ford_fulkerson", bangun_model())
flow_ff = ff.run(S, T)
cetak_augmentasi(ff)
print(f"\n   MAX-FLOW = {flow_ff:.0f}   |   augmentasi = {ff.augmentation_count}")
print(f"   MIN-CUT  = {cut_str(ff)}")

# --- 2. Dinic: tampilkan level graph tiap fase -------------------------------
garis("2) DINIC (level graph + blocking flow)")
_asli = Dinic._build_level_graph
fase = {"n": 0, "log": 0}


def _build_level_graph_dengan_cetak(self, source, sink):
    cetak_augmentasi(self, fase["log"])          # jalur dari fase sebelumnya
    fase["log"] = len(self.delta_logs)
    ok = _asli(self, source, sink)
    if ok:
        fase["n"] += 1
        lv = "  ".join(f"{NAMA[k]}={v}" for k, v in sorted(self.level.items()))
        print(f"   Fase {fase['n']}: level -> {lv}")
    return ok


Dinic._build_level_graph = _build_level_graph_dengan_cetak
dn = AlgorithmRegistry.create("dinic", bangun_model())
fase["log"] = len(dn.delta_logs)
flow_dn = dn.run(S, T)
Dinic._build_level_graph = _asli
print(f"\n   MAX-FLOW = {flow_dn:.0f}   |   fase = {fase['n']}   |   augmentasi = {dn.augmentation_count}")
print(f"   MIN-CUT  = {cut_str(dn)}")
print(f"\n   Hasil FF == Dinic ? {flow_ff == flow_dn}")

# --- 3. Event dinamis: kapasitas A->T turun 5 -> 2 ---------------------------
garis("3) EVENT: kapasitas A->T turun dari 5 menjadi 2")
event = {"edge": (A, T), "new_capacity": 2, "start": S, "goal": T}

t0 = time.perf_counter()
hasil_ff = ff.handle_dynamic_event(dict(event))
waktu_ff = (time.perf_counter() - t0) * 1000
print(f"   Ford-Fulkerson (rekomputasi dari nol): flow {flow_ff:.0f} -> {hasil_ff:.0f}"
      f"   augmentasi ulang = {ff.augmentation_count}")

t0 = time.perf_counter()
hasil_dn = dn.handle_dynamic_event(dict(event))
waktu_dn = (time.perf_counter() - t0) * 1000
print(f"   Dinic (inkremental, lanjut flow lama): flow {flow_dn:.0f} -> {hasil_dn:.0f}"
      f"   augmentasi baru  = {dn.augmentation_count}")

print(f"\n   Hasil sama (optimal global)? {hasil_ff == hasil_dn}")
print(f"   MIN-CUT baru = {cut_str(dn)}")
