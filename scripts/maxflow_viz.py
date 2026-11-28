from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple

import matplotlib

matplotlib.use("Agg")  # headless: tidak butuh layar
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402

Edge = Tuple[int, int]
EPS = 1e-9


def _fmt(x: float) -> str:
    return str(int(x)) if abs(x - round(x)) < 1e-9 else f"{x:.1f}"


def draw_flow_png(
    graph: nx.DiGraph,
    flows: Dict[Edge, float],
    title: str,
    out_path: Path,
    source: Optional[int] = None,
    sink: Optional[int] = None,
    min_cut_edges: Iterable[Edge] = (),
    event_edge: Optional[Edge] = None,
) -> Path:
    """Gambar graf. Merah = ruas jenuh (flow == capacity), abu = ada sisa, putus-putus = flow 0."""
    pos = nx.get_node_attributes(graph, "pos") or nx.spring_layout(graph, seed=1)
    cut = set(map(tuple, min_cut_edges))

    fig, ax = plt.subplots(figsize=(18, 8))
    ax.set_title(title, fontsize=13, fontweight="bold")

    colors, widths, styles = [], [], []
    for u, v, d in graph.edges(data=True):
        cap = float(d.get("capacity", d.get("weight", 1.0)))
        f = flows.get((u, v), 0.0)
        saturated = cap > EPS and f >= cap - EPS
        colors.append("#d62728" if saturated else "#7f7f7f")
        widths.append(1.2 + 4.0 * (f / cap if cap > EPS else 0.0))
        styles.append("solid" if f > EPS else "dashed")

    nx.draw_networkx_edges(
        graph, pos, ax=ax, edge_color=colors, width=widths, style=styles,
        arrows=True, arrowsize=14, node_size=420, connectionstyle="arc3,rad=0.05",
    )
    if event_edge and graph.has_edge(*event_edge):
        nx.draw_networkx_edges(
            graph, pos, ax=ax, edgelist=[event_edge], edge_color="#ff7f0e", width=7,
            alpha=0.35, arrows=False,
        )

    node_colors = []
    for n in graph.nodes():
        node_colors.append("#2ca02c" if n == source else "#1f77b4" if n == sink else "#c7e0f4")
    nx.draw_networkx_nodes(graph, pos, ax=ax, node_size=420, node_color=node_colors,
                            edgecolors="black")
    nx.draw_networkx_labels(graph, pos, ax=ax, font_size=8)

    edge_labels = {}
    for u, v, d in graph.edges(data=True):
        cap = float(d.get("capacity", d.get("weight", 1.0)))
        mark = "*" if (u, v) in cut else ""
        edge_labels[(u, v)] = f"{_fmt(flows.get((u, v), 0.0))}/{_fmt(cap)}{mark}"
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, ax=ax, font_size=7,
                                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.8))

    ax.text(0.01, 0.01,
            "label = flow/capacity (sepeda/menit)  |  merah = jenuh  |  oranye = ruas event  |  * = min-cut",
            transform=ax.transAxes, fontsize=9)
    ax.axis("off")
    fig.tight_layout()
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=130)
    plt.close(fig)
    return out_path