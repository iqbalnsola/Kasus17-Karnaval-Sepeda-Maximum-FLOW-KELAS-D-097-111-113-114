import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import algorithms  # noqa: F401  (registrasi ford_fulkerson, dinic, alias maxflow)
from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader
from config.settings import CASES_DIR, OUTPUT_DIR
from scripts import benchmark_maxflow as bench
from scripts.maxflow_viz import draw_flow_png

DEFAULT_YAML = CASES_DIR / "case_17_karnaval_sepeda.yaml"
EPS = 1e-9


def _snapshot(solver, graph, elapsed_ms: float) -> Dict[str, Any]:
    flows = solver.get_edge_flows()
    cut = [list(e) for e in solver.min_cut_edges]
    cut_cap = sum(float(graph[u][v].get("capacity", graph[u][v].get("weight", 1.0)))
                    for u, v in solver.min_cut_edges)
    saturated = [[u, v] for (u, v), f in flows.items()
                    if f >= float(graph[u][v].get("capacity", 0.0)) - EPS and f > EPS]
    return {
        "max_flow": solver.max_flow_value,
        "min_cut_capacity": cut_cap,
        "min_cut_equals_max_flow": abs(cut_cap - solver.max_flow_value) < 1e-6,
        "min_cut_edges": cut,
        "augmentations": solver.augmentation_count,
        "elapsed_ms": round(elapsed_ms, 4),
        "saturated_edges": saturated,
        "edge_flows": {f"{u}->{v}": f for (u, v), f in flows.items()},
        "_flows_raw": flows,
    }


def run_case(yaml_path: Path, algo_key: str) -> Dict[str, Any]:
    """Jalankan satu algoritma pada skenario: kondisi awal, lalu tiap event."""
    loader = ScenarioLoader(yaml_path)
    plan = loader.get_execution_plan()
    metadata = loader.get_metadata()
    model = loader.build_graph_model()
    solver = AlgorithmRegistry.create(algo_key, model)
    s, t = plan["start_node"], plan["goal_node"]

    t0 = time.perf_counter()
    solver.run(s, t)
    before = _snapshot(solver, model.nx_graph, (time.perf_counter() - t0) * 1000)

    events = []
    for ev in plan.get("events", []):
        edge = tuple(ev["target_edge"])
        old_cap = float(model.nx_graph[edge[0]][edge[1]].get("capacity", 0.0))
        data = {"type": ev["type"], "edge": edge, "start": s, "goal": t,
                "new_capacity": float(ev["new_capacity"])}
        t0 = time.perf_counter()
        solver.handle_dynamic_event(data)
        after = _snapshot(solver, model.nx_graph, (time.perf_counter() - t0) * 1000)
        events.append({"description": ev.get("description", ""), "edge": list(edge),
                        "old_capacity": old_cap, "new_capacity": data["new_capacity"],
                        "result": after})
    return {"algorithm": solver.__class__.__name__, "key": algo_key, "metadata": metadata,
            "source": s, "sink": t, "solver": solver, "graph": model.nx_graph,
            "before": before, "events": events}


def _print_report(res: Dict[str, Any]) -> None:
    print(f"\n=== {res['algorithm']} | {res['metadata'].get('title', '')} ===")
    b = res["before"]
    print(f"[SEBELUM EVENT] max-flow = {b['max_flow']:g} sepeda/menit | "
            f"min-cut = {b['min_cut_capacity']:g} (sama: {b['min_cut_equals_max_flow']}) | "
            f"augmentasi = {b['augmentations']} | waktu = {b['elapsed_ms']} ms")
    print(f"  min-cut edges   : {b['min_cut_edges']}")
    print(f"  ruas jenuh      : {b['saturated_edges']}")
    for ev in res["events"]:
        a = ev["result"]
        u, v = ev["edge"]
        drop = b["max_flow"] - a["max_flow"]
        pct = 100 * drop / b["max_flow"] if b["max_flow"] else 0.0
        print(f"[SESUDAH EVENT] edge {u}->{v}: kapasitas {ev['old_capacity']:g} -> {ev['new_capacity']:g}")
        print(f"  max-flow = {a['max_flow']:g} (turun {drop:g} = {pct:.1f}%) | "
                f"min-cut = {a['min_cut_capacity']:g} (sama: {a['min_cut_equals_max_flow']}) | "
                f"augmentasi = {a['augmentations']} | waktu = {a['elapsed_ms']} ms")
        print(f"  min-cut edges   : {a['min_cut_edges']}")


def _strip(d: Any) -> Any:
    if isinstance(d, dict):
        return {k: _strip(v) for k, v in d.items() if not k.startswith("_")}
    if isinstance(d, list):
        return [_strip(v) for v in d]
    return d


def export_outputs(res: Dict[str, Any], out_dir: Path, tag: str) -> List[Path]:
    """PNG (sebelum & sesudah event) + JSON Max-Flow."""
    paths: List[Path] = []
    graph, s, t = res["graph"], res["source"], res["sink"]
    title0 = res["metadata"].get("title", "Max-Flow")
    b = res["before"]
    paths.append(draw_flow_png(
        _graph_with_caps(res, event_index=None), b["_flows_raw"],
        f"{res['algorithm']} - SEBELUM event | max-flow = {b['max_flow']:g} sepeda/menit\n{title0}",
        out_dir / f"maxflow_{tag}_sebelum.png", s, t, res["before"]["min_cut_edges"]))
    for i, ev in enumerate(res["events"], 1):
        a = ev["result"]
        paths.append(draw_flow_png(
            graph, a["_flows_raw"],
            f"{res['algorithm']} - SESUDAH event {ev['edge'][0]}->{ev['edge'][1]} "
            f"({ev['old_capacity']:g}->{ev['new_capacity']:g}) | max-flow = {a['max_flow']:g} sepeda/menit\n{title0}",
            out_dir / f"maxflow_{tag}_sesudah_event{i}.png", s, t, a["min_cut_edges"],
            event_edge=tuple(ev["edge"])))

    payload = _strip({
        "metadata": res["metadata"], "algorithm": res["algorithm"],
        "source": s, "sink": t, "before_event": res["before"], "events": res["events"],
    })
    jpath = out_dir / f"maxflow_{tag}.json"
    jpath.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    paths.append(jpath)
    return paths


def _graph_with_caps(res: Dict[str, Any], event_index: Optional[int]):
    """Graf dengan kapasitas awal (sebelum event) untuk gambar 'sebelum'."""
    g = res["graph"].copy()
    for ev in res["events"]:
        u, v = ev["edge"]
        g[u][v]["capacity"] = ev["old_capacity"]
    return g


def _print_table(title: str, rows: List[Dict]) -> None:
    print(f"\n### {title}\n")
    print(bench.to_markdown(rows))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="scripts.run_maxflow", description=__doc__,
                                    formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenario", nargs="?", default=str(DEFAULT_YAML), help="path YAML skenario")
    ap.add_argument("-a", "--algorithm", default="maxflow",
                    help="algoritma untuk PNG/JSON: maxflow (=dinic) | dinic | ford_fulkerson")
    ap.add_argument("--no-benchmark", action="store_true", help="lewati 3 eksperimen benchmark")
    ap.add_argument("--out", default=str(OUTPUT_DIR), help="folder output")
    args = ap.parse_args(argv)

    yaml_path, out_dir = Path(args.scenario), Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    generated: List[Path] = []
    results = {}
    for key in ("ford_fulkerson", "dinic"):
        results[key] = run_case(yaml_path, key)
        _print_report(results[key])

    ff, di = results["ford_fulkerson"], results["dinic"]
    same = abs(ff["before"]["max_flow"] - di["before"]["max_flow"]) < 1e-6 and all(
        abs(a["result"]["max_flow"] - b["result"]["max_flow"]) < 1e-6
        for a, b in zip(ff["events"], di["events"]))
    print(f"\n[CEK] Ford-Fulkerson == Dinic (sebelum & sesudah event): {same}")

    main_key = AlgorithmRegistry.resolve(args.algorithm)
    tag = yaml_path.stem
    generated += export_outputs(results[main_key], out_dir, f"{tag}_{main_key}")

    if not args.no_benchmark:
        print("\n\n########## BENCHMARK ##########")
        e1 = bench.experiment_real(yaml_path)
        e2 = bench.experiment_scale()
        e3 = bench.experiment_event(yaml_path)
        e3b = bench.experiment_event_scale()
        _print_table("Eksperimen 1: kasus riil (graf Karanganyar)", e1)
        _print_table("Eksperimen 2: skalabilitas ukuran graf (graf acak, rata-rata 3 seed)", e2)
        _print_table("Eksperimen 3a: event Jl. Lawu pada graf riil", e3)
        _print_table("Eksperimen 3b: event acak pada graf besar (inkremental vs dari nol)", e3b)
        md = out_dir / "benchmark_maxflow.md"
        md.write_text("\n\n".join([
            "## Eksperimen 1: kasus riil\n\n" + bench.to_markdown(e1),
            "## Eksperimen 2: skalabilitas\n\n" + bench.to_markdown(e2),
            "## Eksperimen 3a: event Jl. Lawu\n\n" + bench.to_markdown(e3),
            "## Eksperimen 3b: event pada graf besar\n\n" + bench.to_markdown(e3b),
        ]) + "\n", encoding="utf-8")
        generated.append(md)
        for name, rows in (("exp1_real", e1), ("exp2_scale", e2), ("exp3a_event", e3), ("exp3b_event_scale", e3b)):
            p = out_dir / f"benchmark_{name}.csv"
            bench.to_csv(rows, p)
            generated.append(p)

    print("\n\nFile yang dihasilkan:")
    for p in generated:
        print("  -", p)
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())