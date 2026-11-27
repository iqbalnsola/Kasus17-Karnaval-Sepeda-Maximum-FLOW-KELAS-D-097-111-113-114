from collections import deque
from typing import Any, Dict, List

from algorithms.maxflow.ford_fulkerson import FordFulkerson
from algorithms.registry import AlgorithmRegistry
from core.graph_model import SpatialGraphModel


class Dinic(FordFulkerson):
    """Algoritma Lanjut Maximum Flow (Dinic's Level Graph + Blocking Flow + Incremental Event)."""

    def __init__(self, model: SpatialGraphModel):
        super().__init__(model)
        self.level: Dict[int, int] = {}
        self._neighbors_cache: Dict[int, List[int]] = {}
        self._iter: Dict[int, int] = {}

    def _build_level_graph(self, source: int, sink: int) -> bool:
        """Membangun level graph via BFS dari source pada residual graph."""
        self.level = {source: 0}
        queue = deque([source])

        while queue:
            u = queue.popleft()
            for v in self._neighbors_cache[u]:
                if v not in self.level and self.residual[u][v].get("capacity", 0.0) > self._EPS:
                    self.level[v] = self.level[u] + 1
                    queue.append(v)

        return sink in self.level

    def _dfs_blocking_flow(
        self, u: int, sink: int, pushed: float, path: List[int]
    ) -> float:
        """Mencari blocking flow menggunakan DFS dengan pointer iter (current-arc)."""
        if pushed <= self._EPS:
            return 0.0
        if u == sink:
            return pushed

        neighbors = self._neighbors_cache[u]
        while self._iter[u] < len(neighbors):
            v = neighbors[self._iter[u]]
            cap = self.residual[u][v].get("capacity", 0.0)
            if self.level.get(v) == self.level[u] + 1 and cap > self._EPS:
                path.append(v)
                tr = self._dfs_blocking_flow(v, sink, min(pushed, cap), path)
                if tr > self._EPS:
                    self.residual[u][v]["capacity"] -= tr
                    self.residual[v][u]["capacity"] += tr
                    return tr
                path.pop()
            self._iter[u] += 1

        return 0.0

    def _run_dinic_phases(
        self, source: int, sink: int, initial_flow: float = 0.0
    ) -> float:
        """Menjalankan fase level graph + blocking flow di atas residual graph saat ini."""
        self._neighbors_cache = {
            node: list(self.residual.neighbors(node))
            for node in self.residual.nodes()
        }
        max_flow = initial_flow

        while self._build_level_graph(source, sink):
            self._iter = {node: 0 for node in self.residual.nodes()}
            while True:
                path = [source]
                pushed = self._dfs_blocking_flow(source, sink, float("inf"), path)
                if pushed <= self._EPS:
                    break
                max_flow += pushed
                self.augmentation_count += 1
                self.total_augmentations += 1
                self._log_augmentation(path, pushed, max_flow)

        return max_flow

    def run(self, source_node: int, sink_node: int) -> float:
        """Menjalankan algoritma Dinic dari nol hingga konvergen."""
        self._source = source_node
        self._sink = sink_node
        self.augmentation_count = 0

        self._init_residual_graph()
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

        max_flow = self._run_dinic_phases(source_node, sink_node, initial_flow=0.0)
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

    def _push_residual_flow(self, start: int, target: int, amount: float) -> float:
        """Mendorong/membatalkan aliran sebesar <= amount dari start ke target di residual graph."""
        if start == target or amount <= self._EPS:
            return 0.0

        pushed_total = 0.0
        remaining = amount
        parent: Dict[int, int] = {}

        while remaining > self._EPS and self._bfs(start, target, parent):
            bottleneck = remaining
            curr = target
            while curr != start:
                bottleneck = min(bottleneck, self.residual[parent[curr]][curr]["capacity"])
                curr = parent[curr]

            curr = target
            while curr != start:
                prev = parent[curr]
                self.residual[prev][curr]["capacity"] -= bottleneck
                self.residual[curr][prev]["capacity"] += bottleneck
                curr = prev

            pushed_total += bottleneck
            remaining -= bottleneck

        return pushed_total

    def handle_dynamic_event(self, event_data: Dict[str, Any]) -> float:
        """Memperbarui residual graph secara inkremental tanpa mengulang flow dari nol."""
        start = event_data.get("start", self._source)
        goal = event_data.get("goal", self._sink)

        if (
            self._source is None
            or self._sink is None
            or start != self._source
            or goal != self._sink
            or self.residual.number_of_nodes() == 0
        ):
            return super().handle_dynamic_event(event_data)

        u, v = event_data["edge"]
        if not self.graph.has_edge(u, v):
            raise KeyError(f"Edge ({u}, {v}) tidak ditemukan dalam graf.")

        old_cap = self._edge_capacity(u, v)
        new_cap = float(event_data.get("new_capacity", event_data.get("new_weight", old_cap)))
        self.model.update_edge_capacity(u, v, new_cap)

        self.augmentation_count = 0
        self.log_step(
            event_type="UPDATE_CAPACITY_EVENT",
            state_mutations={
                "target_edge": [u, v],
                "old_capacity": old_cap,
                "new_capacity": new_cap,
                "strategy": "incremental",
                "flow_before_event": self.max_flow_value,
            },
        )

        delta = new_cap - old_cap
        if delta >= 0.0:
            self.residual[u][v]["capacity"] += delta
        else:
            drop = -delta
            slack = self.residual[u][v]["capacity"]
            if slack >= drop - self._EPS:
                self.residual[u][v]["capacity"] = max(0.0, slack - drop)
            else:
                excess = drop - slack
                self.residual[u][v]["capacity"] = 0.0
                self.residual[v][u]["capacity"] = max(
                    0.0, self.residual[v][u]["capacity"] - excess
                )

                # Coba alihkan excess lewat jalur alternatif lokal u -> v lebih dulu
                rerouted = self._push_residual_flow(u, v, excess)
                remaining_excess = excess - rerouted

                # Batalkan sisa kelebihan flow secara terarah ke source & dari sink
                if remaining_excess > self._EPS:
                    canceled_src = (
                        remaining_excess
                        if u == self._source
                        else self._push_residual_flow(u, self._source, remaining_excess)
                    )
                    canceled_snk = (
                        remaining_excess
                        if v == self._sink
                        else self._push_residual_flow(self._sink, v, remaining_excess)
                    )
                    canceled = min(canceled_src, canceled_snk)
                    self.max_flow_value = max(0.0, self.max_flow_value - canceled)

        self.max_flow_value = self._run_dinic_phases(
            self._source, self._sink, initial_flow=self.max_flow_value
        )
        _, cut_edges = self.compute_min_cut(self._source)

        self.log_step(
            event_type="MAX_FLOW_COMPUTED",
            state_mutations={
                "max_flow": self.max_flow_value,
                "augmentations": self.augmentation_count,
                "min_cut_edges": [list(edge) for edge in cut_edges],
            },
        )
        return self.max_flow_value


AlgorithmRegistry.register("dinic", Dinic)
AlgorithmRegistry.register_alias("maxflow", "dinic")
