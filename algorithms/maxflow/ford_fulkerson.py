from collections import deque
from typing import Any, Dict, List, Optional, Set, Tuple
import networkx as nx

from algorithms.registry import AlgorithmRegistry
from core.base_algorithm import BaseGraphAlgorithm
from core.graph_model import SpatialGraphModel


class FordFulkerson(BaseGraphAlgorithm):
    """Algoritma Dasar Maximum Flow (Edmonds-Karp / BFS Augmenting Path)."""

    SUPPORTED_EVENT_TYPES = frozenset({"DYNAMIC_EDGE_CAPACITY"})
    _EPS = 1e-9

    def __init__(self, model: SpatialGraphModel):
        super().__init__(model)
        self.residual = nx.DiGraph()
        self._source: Optional[int] = None
        self._sink: Optional[int] = None
        self.max_flow_value: float = 0.0
        self.augmentation_count: int = 0
        self.total_augmentations: int = 0
        self.min_cut_reachable: Set[int] = set()
        self.min_cut_edges: List[Tuple[int, int]] = []

    def _edge_capacity(self, u: int, v: int) -> float:
        data = self.graph[u][v]
        return float(data.get("capacity", data.get("weight", 1.0)))

    def _init_residual_graph(self) -> None:
        """Membangun residual graph awal dari graf asli."""
        self.residual.clear()
        self.residual.add_nodes_from(self.graph.nodes())

        for u, v in self.graph.edges():
            cap = self._edge_capacity(u, v)
            if self.residual.has_edge(u, v):
                self.residual[u][v]["capacity"] += cap
            else:
                self.residual.add_edge(u, v, capacity=cap)

            if not self.residual.has_edge(v, u):
                self.residual.add_edge(v, u, capacity=0.0)

    def _bfs(self, source: int, sink: int, parent: Dict[int, int]) -> bool:
        """Mencari augmenting path terpendek (berdasarkan jumlah hop) di residual graph."""
        parent.clear()
        visited = {source}
        queue = deque([source])

        while queue:
            u = queue.popleft()
            for v in self.residual.neighbors(u):
                capacity = self.residual[u][v].get("capacity", 0.0)
                if v not in visited and capacity > self._EPS:
                    queue.append(v)
                    visited.add(v)
                    parent[v] = u
                    if v == sink:
                        return True
        return False

    def compute_min_cut(
        self, source_node: Optional[int] = None
    ) -> Tuple[Set[int], List[Tuple[int, int]]]:
        """Menghitung s-t minimum cut dari residual graph setelah max-flow konvergen."""
        src = self._source if source_node is None else source_node
        if src is None or src not in self.residual:
            self.min_cut_reachable = set()
            self.min_cut_edges = []
            return self.min_cut_reachable, self.min_cut_edges

        reachable: Set[int] = {src}
        queue = deque([src])
        while queue:
            u = queue.popleft()
            for v in self.residual.neighbors(u):
                if v not in reachable and self.residual[u][v].get("capacity", 0.0) > self._EPS:
                    reachable.add(v)
                    queue.append(v)

        cut_edges = [
            (u, v)
            for u, v in self.graph.edges()
            if u in reachable and v not in reachable
        ]
        self.min_cut_reachable = reachable
        self.min_cut_edges = cut_edges
        return reachable, cut_edges

    def get_edge_flows(self) -> Dict[Tuple[int, int], float]:
        """Mengembalikan aliran (flow) aktual pada setiap edge di graf asli."""
        flows: Dict[Tuple[int, int], float] = {}
        for u, v in self.graph.edges():
            cap = self._edge_capacity(u, v)
            if not self.residual.has_edge(u, v):
                flows[(u, v)] = 0.0
                continue
            res_uv = self.residual[u][v].get("capacity", cap)
            net_uv = cap - res_uv
            flows[(u, v)] = min(cap, max(0.0, net_uv))
        return flows

    def _log_augmentation(self, path: List[int], path_flow: float, current_max_flow: float) -> None:
        residual_changes = [
            {
                "edge": [u, v],
                "forward_residual": self.residual[u][v]["capacity"],
                "reverse_residual": self.residual[v][u]["capacity"],
            }
            for u, v in zip(path[:-1], path[1:])
        ]
        self.log_step(
            event_type="AUGMENTING_PATH_FOUND",
            state_mutations={
                "path": path,
                "bottleneck": path_flow,
                "flow_added": path_flow,
                "current_max_flow": current_max_flow,
                "residual_changes": residual_changes,
            },
        )

    def run(self, source_node: int, sink_node: int) -> float:
        """Menjalankan Ford-Fulkerson (Edmonds-Karp) dari nol hingga konvergen."""
        self._source = source_node
        self._sink = sink_node
        self.augmentation_count = 0

        self._init_residual_graph()
        max_flow = 0.0

        self.log_step(
            event_type="INITIALIZATION",
            state_mutations={
                "algorithm": self.__class__.__name__,
                "source": source_node,
                "sink": sink_node,
                "max_flow": 0.0,
            },
        )

        if (
            source_node == sink_node
            or source_node not in self.residual
            or sink_node not in self.residual
        ):
            self.max_flow_value = 0.0
            self.compute_min_cut(source_node)
            return 0.0

        parent: Dict[int, int] = {}
        while self._bfs(source_node, sink_node, parent):
            path_flow = float("inf")
            s = sink_node
            while s != source_node:
                path_flow = min(path_flow, self.residual[parent[s]][s]["capacity"])
                s = parent[s]

            path = []
            s = sink_node
            while s != source_node:
                path.append(s)
                s = parent[s]
            path.append(source_node)
            path.reverse()

            v = sink_node
            while v != source_node:
                u = parent[v]
                self.residual[u][v]["capacity"] -= path_flow
                self.residual[v][u]["capacity"] += path_flow
                v = parent[v]

            max_flow += path_flow
            self.augmentation_count += 1
            self.total_augmentations += 1
            self._log_augmentation(path, path_flow, max_flow)

        self.max_flow_value = max_flow
        _, cut_edges = self.compute_min_cut(source_node)
        self.log_step(
            event_type="MAX_FLOW_COMPUTED",
            state_mutations={
                "max_flow": max_flow,
                "augmentations": self.augmentation_count,
                "min_cut_edges": [list(edge) for edge in cut_edges],
            },
        )
        return max_flow

    def handle_dynamic_event(self, event_data: Dict[str, Any]) -> float:
        """Memperbarui kapasitas edge dan menghitung ulang residual graph dari nol."""
        u, v = event_data["edge"]
        if not self.graph.has_edge(u, v):
            raise KeyError(f"Edge ({u}, {v}) tidak ditemukan dalam graf.")

        old_cap = self._edge_capacity(u, v)
        new_cap = float(event_data.get("new_capacity", event_data.get("new_weight", old_cap)))
        self.model.update_edge_capacity(u, v, new_cap)

        self.log_step(
            event_type="UPDATE_CAPACITY_EVENT",
            state_mutations={
                "target_edge": [u, v],
                "old_capacity": old_cap,
                "new_capacity": new_cap,
                "strategy": "recompute_from_scratch",
            },
        )

        start = event_data.get("start", self._source)
        goal = event_data.get("goal", self._sink)
        return self.run(start, goal)


AlgorithmRegistry.register("ford_fulkerson", FordFulkerson)
