import random
import statistics
import time
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import algorithms  # noqa: F401  (memicu registrasi algoritma)
from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader
from core.graph_model import SpatialGraphModel

ALGOS = ("ford_fulkerson", "dinic")


def _median_ms(fn: Callable[[], None], repeat: int) -> float:
    samples = []
    for _ in range(repeat):
        t = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - t) * 1000)
    return statistics.median(samples)


def random_network(n: int, density: int = 4, seed: int = 0, cap_max: int = 100) -> SpatialGraphModel:
    """Graf acak berarah n simpul (source=0, sink=n-1), ~density*n edge, dijamin ada jalur 0->n-1."""
    rng = random.Random(seed)
    m = SpatialGraphModel()
    for i in range(n):
        m.add_spatial_node(i, label=str(i), pos=(float(i), 0.0))
    edges = {}
    for i in range(n - 1):  # tulang punggung supaya sink terjangkau
        edges[(i, i + 1)] = rng.randint(1, cap_max)
    while len(edges) < density * n:
        u, v = rng.sample(range(n), 2)
        edges.setdefault((u, v), rng.randint(1, cap_max))
    for (u, v), c in edges.items():
        m.add_weighted_edge(u, v, 1.0, float(c))
    return m


# Eksperimen 1
def experiment_real(yaml_path: Path, repeat: int = 200) -> List[Dict]:
    rows = []
    for key in ALGOS:
        loader = ScenarioLoader(yaml_path)
        plan = loader.get_execution_plan()
        s, t = plan["start_node"], plan["goal_node"]

        def once():
            AlgorithmRegistry.create(key, loader.build_graph_model()).run(s, t)

        solver = AlgorithmRegistry.create(key, loader.build_graph_model())
        flow = solver.run(s, t)
        g = solver.graph
        rows.append({
            "algoritma": key, "simpul": g.number_of_nodes(), "edge": g.number_of_edges(),
            "max_flow": flow, "augmentasi": solver.augmentation_count,
            "waktu_ms": round(_median_ms(once, repeat), 4),
        })
    return rows


# Eksperimen 2
def experiment_scale(sizes=(20, 50, 100, 200, 400, 800), seeds=(1, 2, 3)) -> List[Dict]:
    rows = []
    for n in sizes:
        agg = {k: {"ms": [], "aug": [], "flow": []} for k in ALGOS}
        for seed in seeds:
            for key in ALGOS:
                model = random_network(n, seed=seed)
                solver = AlgorithmRegistry.create(key, model)
                t = time.perf_counter()
                flow = solver.run(0, n - 1)
                agg[key]["ms"].append((time.perf_counter() - t) * 1000)
                agg[key]["aug"].append(solver.augmentation_count)
                agg[key]["flow"].append(flow)
        same = agg["ford_fulkerson"]["flow"] == agg["dinic"]["flow"]
        ff_ms = statistics.mean(agg["ford_fulkerson"]["ms"])
        di_ms = statistics.mean(agg["dinic"]["ms"])
        rows.append({
            "simpul": n, "edge": 4 * n,
            "FF_ms": round(ff_ms, 3), "Dinic_ms": round(di_ms, 3),
            "FF_aug": round(statistics.mean(agg["ford_fulkerson"]["aug"]), 1),
            "Dinic_aug": round(statistics.mean(agg["dinic"]["aug"]), 1),
            "speedup_FF/Dinic": round(ff_ms / di_ms, 2) if di_ms > 0 else float("nan"),
            "flow_sama": same,
        })
    return rows


# Eksperimen 3
def experiment_event(yaml_path: Path, repeat: int = 200) -> List[Dict]:
    """Event Jl. Lawu: rekomputasi (FF) vs inkremental (Dinic) + Dinic yang direkomputasi dari nol."""
    loader = ScenarioLoader(yaml_path)
    plan = loader.get_execution_plan()
    s, t = plan["start_node"], plan["goal_node"]
    ev = plan["events"][0]
    event_data = {"edge": tuple(ev["target_edge"]), "new_capacity": float(ev["new_capacity"]),
                    "start": s, "goal": t}

    # Ground truth: bangun graf baru dengan kapasitas event lalu hitung dari nol (optimum global)
    gt_model = loader.build_graph_model()
    gt_model.update_edge_capacity(*event_data["edge"], event_data["new_capacity"])
    truth = AlgorithmRegistry.create("dinic", gt_model).run(s, t)

    variants: List[Tuple[str, str, bool]] = [
        ("ford_fulkerson", "rekomputasi dari nol", False),
        ("dinic", "rekomputasi dari nol", True),
        ("dinic", "inkremental (lanjut flow lama)", False),
    ]
    rows = []
    for key, label, force_scratch in variants:
        def prepare():
            solver = AlgorithmRegistry.create(key, loader.build_graph_model())
            solver.run(s, t)
            return solver

        def apply(solver):
            if force_scratch:  # Dinic.run langsung = rekomputasi penuh
                solver.model.update_edge_capacity(*event_data["edge"], event_data["new_capacity"])
                return solver.run(s, t)
            return solver.handle_dynamic_event(dict(event_data))

        solver = prepare()
        before = solver.max_flow_value
        after = apply(solver)
        aug = solver.augmentation_count

        samples = []
        for _ in range(repeat):
            sv = prepare()
            t0 = time.perf_counter()
            apply(sv)
            samples.append((time.perf_counter() - t0) * 1000)
        rows.append({
            "algoritma": key, "strategi": label, "flow_sebelum": before, "flow_sesudah": after,
            "augmentasi_event": aug, "waktu_event_ms": round(statistics.median(samples), 4),
            "optimum_global": truth, "sama_dgn_optimum": abs(after - truth) < 1e-6,
        })
    return rows


def experiment_event_scale(n: int = 400, trials: int = 30, seed: int = 7) -> List[Dict]:
    """Event pada graf besar: apakah hasil inkremental selalu sama dengan optimum global?"""
    rng = random.Random(seed)
    inc_ms, scr_ms, ok = [], [], 0
    for _ in range(trials):
        base = random_network(n, seed=rng.randint(0, 10**6))
        edges = list(base.nx_graph.edges())
        e = rng.choice(edges)
        new_cap = float(rng.randint(0, 20))
        ev = {"edge": e, "new_capacity": new_cap, "start": 0, "goal": n - 1}

        d = AlgorithmRegistry.create("dinic", base)
        d.run(0, n - 1)
        t0 = time.perf_counter()
        inc = d.handle_dynamic_event(dict(ev))
        inc_ms.append((time.perf_counter() - t0) * 1000)

        # graf `base` sudah memuat kapasitas baru (diubah oleh handle_dynamic_event)
        ref_model = SpatialGraphModel(base.nx_graph.copy())
        t0 = time.perf_counter()
        scratch = AlgorithmRegistry.create("dinic", ref_model).run(0, n - 1)
        scr_ms.append((time.perf_counter() - t0) * 1000)
        ok += abs(inc - scratch) < 1e-6
    return [{
        "simpul": n, "percobaan_event": trials,
        "inkremental_ms": round(statistics.mean(inc_ms), 3),
        "dari_nol_ms": round(statistics.mean(scr_ms), 3),
        "hasil_sama_optimum": f"{ok}/{trials}",
    }]


# Format tabel
def to_markdown(rows: List[Dict]) -> str:
    if not rows:
        return ""
    cols = list(rows[0].keys())
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    return "\n".join(out)


def to_csv(rows: List[Dict], path: Path) -> None:
    import csv
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)