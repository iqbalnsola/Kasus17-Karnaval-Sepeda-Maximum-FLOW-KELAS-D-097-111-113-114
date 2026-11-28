import random
from collections import deque

import networkx as nx
import pytest

from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader
from config.settings import CASES_DIR
from core.graph_model import SpatialGraphModel
from core.simulation_runner import SimulationRunner

ALGORITMA = ["ford_fulkerson", "dinic"]
CLRS = [(0, 1, 16), (0, 2, 13), (1, 3, 12), (2, 1, 4), (2, 4, 14),
        (3, 2, 9), (3, 5, 20), (4, 3, 7), (4, 5, 4)]
PEMBATALAN = [(0, 1, 1), (1, 2, 1), (2, 5, 1), (1, 3, 1), (3, 5, 1), (0, 4, 1), (4, 2, 1)]
YAML_KASUS_17 = CASES_DIR / "case_17_karnaval_sepeda.yaml"


# -- HELPER
def bangun_model(edges, n):
    model = SpatialGraphModel()
    for i in range(n):
        model.add_spatial_node(i, label=f"N{i}", pos=(float(i), 0.0))
    for u, v, c in edges:
        model.add_weighted_edge(u, v, weight=1.0, capacity=c)
    return model


def jalankan(nama, edges, n, s, t):
    solver = AlgorithmRegistry.create(nama, bangun_model(edges, n))
    flow = solver.run(s, t)
    return solver, flow


def kirim_event(solver, edge, kapasitas_baru, s, t):
    return solver.handle_dynamic_event(
        {"edge": tuple(edge), "new_capacity": kapasitas_baru, "start": s, "goal": t}
    )


def graf_acak(seed, n=9, p=0.35):
    rnd = random.Random(seed)
    edges = [(u, v, rnd.randint(1, 20)) for u in range(n) for v in range(n)
             if u != v and rnd.random() < p]
    return n, edges


def oracle(graph, n, s, t):
    g = nx.DiGraph()
    g.add_nodes_from(range(n))
    for u, v, d in graph.edges(data=True):
        g.add_edge(u, v, capacity=d["capacity"])
    return nx.maximum_flow_value(g, s, t)


def kapasitas_cut(solver):
    return sum(solver._edge_capacity(u, v) for u, v in solver.min_cut_edges)


def terhubung(graph, dihapus, s, t):
    lihat, q = {s}, deque([s])
    while q:
        u = q.popleft()
        for v in graph.successors(u):
            if (u, v) not in dihapus and v not in lihat:
                lihat.add(v)
                q.append(v)
    return t in lihat


# -- REGISTRY
def test_registry_memuat_ford_fulkerson_dan_dinic():
    assert "ford_fulkerson" in AlgorithmRegistry.available()
    assert "dinic" in AlgorithmRegistry.available()


def test_alias_maxflow_mengarah_ke_dinic():
    assert AlgorithmRegistry.resolve("maxflow") == "dinic"

# -- CLRS
@pytest.mark.parametrize("nama", ALGORITMA)
def test_clrs_bernilai_23(nama):
    _, flow = jalankan(nama, CLRS, 6, 0, 5)
    assert flow == 23

# -- PEMBATALAN ALIRAN
@pytest.mark.parametrize("nama", ALGORITMA)
def test_aliran_lama_dibatalkan_lewat_edge_balik(nama):
    _, flow = jalankan(nama, PEMBATALAN, 6, 0, 5)
    assert flow == 2


@pytest.mark.parametrize("nama", ALGORITMA)
@pytest.mark.parametrize("seed", range(40))
def test_graf_besar_sama_dengan_networkx(nama, seed):
    n, edges = graf_acak(seed, n=16, p=0.25)
    solver, flow = jalankan(nama, edges, n, 0, n - 1)
    assert flow == pytest.approx(oracle(solver.graph, n, 0, n - 1))

# -- MIN CUT
@pytest.mark.parametrize("nama", ALGORITMA)
@pytest.mark.parametrize("seed", range(20))
def test_min_cut_sama_dengan_max_flow(nama, seed):
    n, edges = graf_acak(seed)
    solver, flow = jalankan(nama, edges, n, 0, n - 1)
    assert kapasitas_cut(solver) == pytest.approx(flow)


@pytest.mark.parametrize("nama", ALGORITMA)
@pytest.mark.parametrize("seed", range(20))
def test_min_cut_memisahkan_source_dan_sink(nama, seed):
    n, edges = graf_acak(seed)
    solver, _ = jalankan(nama, edges, n, 0, n - 1)
    assert not terhubung(solver.graph, set(solver.min_cut_edges), 0, n - 1)

# -- PERBANDINGAN ALGORITMA
@pytest.mark.parametrize("seed", range(30))
def test_ford_fulkerson_sama_dengan_dinic(seed):
    n, edges = graf_acak(seed)
    _, a = jalankan("ford_fulkerson", edges, n, 0, n - 1)
    _, b = jalankan("dinic", edges, n, 0, n - 1)
    assert a == pytest.approx(b)

# -- EVENT DINAMIS
@pytest.mark.parametrize("nama", ALGORITMA)
def test_event_menurunkan_kapasitas_pada_clrs(nama):
    solver, _ = jalankan(nama, CLRS, 6, 0, 5)
    assert kirim_event(solver, (3, 5), 7, 0, 5) == 11


@pytest.mark.parametrize("nama", ALGORITMA)
def test_event_di_luar_min_cut_tidak_mengubah_flow(nama):
    solver, _ = jalankan(nama, CLRS, 6, 0, 5)
    assert kirim_event(solver, (3, 5), 30, 0, 5) == 23


@pytest.mark.parametrize("nama", ALGORITMA)
@pytest.mark.parametrize("seed", range(30))
def test_event_tunggal_acak_sama_dengan_networkx(nama, seed):
    n, edges = graf_acak(seed)
    rnd = random.Random(seed + 1000)
    u, v, _ = rnd.choice(edges)
    solver, _ = jalankan(nama, edges, n, 0, n - 1)
    flow = kirim_event(solver, (u, v), rnd.randint(0, 25), 0, n - 1)
    assert flow == pytest.approx(oracle(solver.graph, n, 0, n - 1))


@pytest.mark.parametrize("nama", ALGORITMA)
@pytest.mark.parametrize("seed", range(30))
def test_event_beruntun_sama_dengan_networkx(nama, seed):
    n, edges = graf_acak(seed)
    rnd = random.Random(seed + 2000)
    solver, _ = jalankan(nama, edges, n, 0, n - 1)
    for _ in range(4):
        u, v, _ = rnd.choice(edges)
        flow = kirim_event(solver, (u, v), rnd.randint(0, 25), 0, n - 1)
        assert flow == pytest.approx(oracle(solver.graph, n, 0, n - 1))


@pytest.mark.parametrize("seed", range(30))
def test_dinic_inkremental_sama_dengan_ford_fulkerson_rekomputasi(seed):
    n, edges = graf_acak(seed)
    rnd = random.Random(seed + 3000)
    u, v, _ = rnd.choice(edges)
    kapasitas_baru = rnd.randint(0, 25)
    ff, _ = jalankan("ford_fulkerson", edges, n, 0, n - 1)
    dn, _ = jalankan("dinic", edges, n, 0, n - 1)
    a = kirim_event(ff, (u, v), kapasitas_baru, 0, n - 1)
    b = kirim_event(dn, (u, v), kapasitas_baru, 0, n - 1)
    assert a == pytest.approx(b)


@pytest.mark.parametrize("nama", ALGORITMA)
def test_event_pada_edge_yang_tidak_ada(nama):
    solver, _ = jalankan(nama, CLRS, 6, 0, 5)
    with pytest.raises(KeyError):
        kirim_event(solver, (5, 0), 3, 0, 5)

# -- KAPASITAS NOL
@pytest.mark.parametrize("nama", ALGORITMA)
def test_kapasitas_nol_pada_satu_satunya_jalur(nama):
    _, flow = jalankan(nama, [(0, 1, 0), (1, 2, 7)], 3, 0, 2)
    assert flow == 0


@pytest.mark.parametrize("nama", ALGORITMA)
def test_kapasitas_nol_tidak_menghalangi_jalur_lain(nama):
    edges = [(0, 1, 0), (1, 3, 5), (0, 2, 6), (2, 3, 4)]
    _, flow = jalankan(nama, edges, 4, 0, 3)
    assert flow == 4

# -- SINK TAK TERJANGKAU
@pytest.mark.parametrize("nama", ALGORITMA)
def test_sink_tak_terjangkau(nama):
    solver, flow = jalankan(nama, [(0, 1, 5), (2, 3, 4)], 4, 0, 3)
    assert flow == 0
    assert kapasitas_cut(solver) == 0

# -- LOG TRACE
@pytest.mark.parametrize("nama", ALGORITMA)
def test_log_augmentasi_mencatat_bottleneck(nama):
    solver, flow = jalankan(nama, CLRS, 6, 0, 5)
    log = [x for x in solver.delta_logs if x["event_type"] == "AUGMENTING_PATH_FOUND"]
    assert len(log) == solver.augmentation_count
    assert sum(x["mutations"]["bottleneck"] for x in log) == pytest.approx(flow)

# -- SKENARIO KASUS 17
@pytest.mark.parametrize("nama", ALGORITMA)
def test_skenario_kasus_17_melalui_runner(nama):
    loader = ScenarioLoader(YAML_KASUS_17)
    model = loader.build_graph_model()
    plan = loader.get_execution_plan()
    n = max(model.nx_graph.nodes) + 1
    s, t = plan["start_node"], plan["goal_node"]
    sebelum = oracle(model.nx_graph, n, s, t)
    solver = AlgorithmRegistry.create(nama, model)
    hasil = SimulationRunner(solver, plan, loader.get_metadata()).execute()
    assert hasil.initial_cost == pytest.approx(sebelum)
    assert len(hasil.reroutes) == len(plan["events"])
    assert hasil.reroutes[-1].cost == pytest.approx(oracle(model.nx_graph, n, s, t))
    assert hasil.reroutes[-1].cost <= hasil.initial_cost