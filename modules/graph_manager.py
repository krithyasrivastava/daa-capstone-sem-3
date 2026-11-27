"""Graph construction and Dijkstra shortest-path query manager."""

from __future__ import annotations

import pandas as pd

from algorithms.dijkstra import dijkstra_all, dijkstra_path


class GraphManager:
    """Builds and queries the weighted delivery network adjacency list."""

    def __init__(
        self,
        locations_df: pd.DataFrame,
        routes_df: pd.DataFrame,
        directed: bool = False,
    ) -> None:
        self.locations_df = locations_df.copy()
        self.routes_df = routes_df.copy()
        self.directed = directed
        self.location_names: dict[str, str] = {
            str(r["location_id"]): str(r["location_name"])
            for _, r in self.locations_df.iterrows()
        }
        self.adjacency_list: dict[str, list[tuple[str, float]]] = self._build_adjacency_list()

    def _build_adjacency_list(self) -> dict[str, list[tuple[str, float]]]:
        """Construct adjacency list mapping location_id -> [(neighbor_id, distance)]."""
        adj: dict[str, list[tuple[str, float]]] = {
            str(loc_id): [] for loc_id in self.locations_df["location_id"]
        }
        for _, row in self.routes_df.iterrows():
            u = str(row["source"])
            v = str(row["destination"])
            dist = float(row["distance"])
            adj.setdefault(u, []).append((v, dist))
            adj.setdefault(v, [])
            if not self.directed:
                adj[v].append((u, dist))
        return adj

    def get_node_label(self, location_id: str) -> str:
        """Return display label 'LOC01 - Central Depot (Hub)'."""
        name = self.location_names.get(location_id, location_id)
        return f"{location_id} — {name}" if name != location_id else location_id

    def adjacency_table_df(self) -> pd.DataFrame:
        """Return human-readable adjacency list summary table."""
        rows = []
        for node in sorted(self.adjacency_list.keys()):
            neighbors = sorted(self.adjacency_list[node], key=lambda item: item[0])
            formatted = ", ".join(f"{nbr} ({dist:.1f} km)" for nbr, dist in neighbors)
            rows.append(
                {
                    "Location ID": node,
                    "Location Name": self.location_names.get(node, node),
                    "Degree": len(neighbors),
                    "Connected Neighbors": formatted or "Isolated",
                }
            )
        return pd.DataFrame(rows)

    def shortest_paths_from(self, source: str) -> tuple[pd.DataFrame, float]:
        """Run Dijkstra from source to all locations and return formatted DataFrame."""
        distances, _, elapsed = dijkstra_all(self.adjacency_list, source)
        rows = []
        for node in sorted(distances.keys()):
            d = distances[node]
            path, _, _ = dijkstra_path(self.adjacency_list, source, node)
            rows.append(
                {
                    "Target ID": node,
                    "Target Location": self.location_names.get(node, node),
                    "Shortest Distance (km)": round(d, 2) if d != float("inf") else float("inf"),
                    "Reachable": "Yes" if d != float("inf") else "No",
                    "Path": " -> ".join(path) if path else "Unreachable",
                }
            )
        return pd.DataFrame(rows), elapsed

    def shortest_path_between(self, source: str, target: str) -> tuple[list[str], float, float]:
        """Find shortest path sequence and distance between any two nodes."""
        return dijkstra_path(self.adjacency_list, source, target)
