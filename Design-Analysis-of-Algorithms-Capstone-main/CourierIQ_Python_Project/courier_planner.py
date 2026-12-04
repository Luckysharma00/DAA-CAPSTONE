"""CourierIQ: integrated courier route and parcel packing planner.

Algorithms:
- Merge sort: deadline/priority parcel ordering
- 0/1 knapsack DP: select parcels under vehicle capacity
- Dijkstra: shortest paths on a weighted undirected road graph
- Nearest-neighbour TSP heuristic: approximate multi-stop route
- time.perf_counter: component runtime measurements
"""
from __future__ import annotations
import argparse, csv, heapq, json, math, random, time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

@dataclass
class Parcel:
    parcel_id: str
    destination: str
    weight: float
    priority: int
    deadline: int

def merge_sort_parcels(items: List[Parcel]) -> List[Parcel]:
    """Stable O(n log n) merge sort: earliest deadline, then higher priority."""
    if len(items) <= 1:
        return items[:]
    mid = len(items) // 2
    left, right = merge_sort_parcels(items[:mid]), merge_sort_parcels(items[mid:])
    out, i, j = [], 0, 0
    def key(p): return (p.deadline, -p.priority, p.parcel_id)
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]

def knapsack_dp(parcels: List[Parcel], capacity: float, scale: int = 10):
    """0/1 knapsack maximizing total priority; weights discretized to 0.1 kg."""
    cap = int(round(capacity * scale))
    weights = [int(round(p.weight * scale)) for p in parcels]
    n = len(parcels)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = weights[i - 1], parcels[i - 1].priority
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]
            if wt <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - wt] + val)
    chosen, c = [], cap
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(parcels[i - 1])
            c -= weights[i - 1]
    chosen.reverse()
    chosen_ids = {p.parcel_id for p in chosen}
    return {
        "selected": chosen,
        "deferred": [p for p in parcels if p.parcel_id not in chosen_ids],
        "total_priority": dp[n][cap],
        "total_weight": sum(p.weight for p in chosen),
        "dp_table": dp,
    }

class RoadGraph:
    """Weighted adjacency-list graph; edge weights represent road distance in km."""
    def __init__(self):
        self.adj: Dict[str, List[Tuple[str, float]]] = {}
    def add_edge(self, a: str, b: str, distance: float):
        if distance < 0: raise ValueError("Dijkstra requires non-negative edge weights.")
        self.adj.setdefault(a, []).append((b, distance))
        self.adj.setdefault(b, []).append((a, distance))
    def dijkstra(self, source: str):
        distances = {v: math.inf for v in self.adj}
        previous = {v: None for v in self.adj}
        if source not in self.adj: raise ValueError(f"Unknown graph node: {source}")
        distances[source] = 0.0
        pq = [(0.0, source)]
        while pq:
            d, u = heapq.heappop(pq)
            if d != distances[u]: continue
            for v, w in self.adj[u]:
                nd = d + w
                if nd < distances[v]:
                    distances[v], previous[v] = nd, u
                    heapq.heappush(pq, (nd, v))
        return distances, previous
    @staticmethod
    def reconstruct_path(previous, source, target):
        if target not in previous: return []
        path, cur = [], target
        while cur is not None:
            path.append(cur)
            if cur == source: break
            cur = previous[cur]
        if not path or path[-1] != source: return []
        return list(reversed(path))

def nearest_neighbor_tour(graph: RoadGraph, depot: str, stops: List[str]):
    """Approximate TSP using repeated Dijkstra + nearest unvisited stop."""
    unvisited = set(stops)
    route, legs, total = [depot], [], 0.0
    current = depot
    cache = {}
    while unvisited:
        if current not in cache: cache[current] = graph.dijkstra(current)
        distances, _ = cache[current]
        reachable = [(distances.get(v, math.inf), v) for v in unvisited]
        distance, nxt = min(reachable)
        if math.isinf(distance):
            raise ValueError(f"No road path from {current} to any remaining stop: {sorted(unvisited)}")
        leg_distances, previous = cache[current]
        path = graph.reconstruct_path(previous, current, nxt)
        legs.append({"from": current, "to": nxt, "distance_km": distance, "path": path})
        total += distance
        route.append(nxt)
        unvisited.remove(nxt)
        current = nxt
    distances, previous = graph.dijkstra(current)
    back = distances.get(depot, math.inf)
    if math.isinf(back): raise ValueError(f"No return path from {current} to depot {depot}")
    path_back = graph.reconstruct_path(previous, current, depot)
    legs.append({"from": current, "to": depot, "distance_km": back, "path": path_back})
    total += back
    route.append(depot)
    return route, legs, total

def load_parcels(path: Path) -> List[Parcel]:
    with path.open(newline="", encoding="utf-8") as f:
        return [Parcel(r["parcel_id"], r["destination"], float(r["weight_kg"]),
                       int(r["priority"]), int(r["deadline_hour"])) for r in csv.DictReader(f)]

def load_graph(path: Path) -> RoadGraph:
    graph = RoadGraph()
    with path.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            graph.add_edge(r["from"], r["to"], float(r["distance_km"]))
    return graph

def run_planner(parcel_file: Path, edge_file: Path, depot: str, capacity: float):
    parcels = load_parcels(parcel_file)
    graph = load_graph(edge_file)
    timings = {}
    t = time.perf_counter(); ordered = merge_sort_parcels(parcels); timings["sorting_ms"] = (time.perf_counter()-t)*1000
    t = time.perf_counter(); packing = knapsack_dp(ordered, capacity); timings["knapsack_dp_ms"] = (time.perf_counter()-t)*1000
    destinations = sorted({p.destination for p in packing["selected"]})
    t = time.perf_counter(); route, legs, route_km = nearest_neighbor_tour(graph, depot, destinations); timings["route_planning_ms"] = (time.perf_counter()-t)*1000
    return ordered, packing, route, legs, route_km, timings

def print_report(result, capacity):
    ordered, packing, route, legs, route_km, timings = result
    print("\n" + "="*66 + "\n COURIERIQ — INTELLIGENT COURIER PLANNING REPORT\n" + "="*66)
    print(f"\nVehicle capacity: {capacity:.1f} kg")
    print("\n[1] PRIORITIZED PARCELS (deadline asc, priority desc)")
    for p in ordered:
        print(f"  {p.parcel_id:7} | {p.destination:14} | {p.weight:5.1f} kg | priority {p.priority:2} | due {p.deadline:02}:00")
    print("\n[2] DYNAMIC-PROGRAMMING PACKING PLAN")
    print(f"  Selected: {len(packing['selected'])} parcels | {packing['total_weight']:.1f} kg | priority score {packing['total_priority']}")
    for p in packing["selected"]: print(f"  + {p.parcel_id} -> {p.destination} ({p.weight:.1f} kg)")
    if packing["deferred"]:
        print("  Deferred: " + ", ".join(p.parcel_id for p in packing["deferred"]))
    print("\n[3] DIJKSTRA + NEAREST-NEIGHBOUR DELIVERY ROUTE")
    print("  " + " -> ".join(route))
    for leg in legs:
        print(f"  {leg['from']} -> {leg['to']}: {leg['distance_km']:.2f} km | path: {' -> '.join(leg['path'])}")
    print(f"  TOTAL APPROXIMATE ROUND TRIP: {route_km:.2f} km")
    print("\n[4] COMPONENT RUNTIME")
    for name, ms in timings.items(): print(f"  {name:22}: {ms:.4f} ms")
    print("\nNote: knapsack maximizes priority score; route is a nearest-neighbour TSP approximation.")
    print("="*66)

def benchmark():
    """Generate synthetic inputs and time the core algorithms at increasing sizes."""
    rng = random.Random(17)
    rows = []
    for n in (10, 25, 50, 100, 200):
        items = [Parcel(f"P{i}", f"N{i%20}", rng.uniform(.5, 8), rng.randint(1, 20), rng.randint(9, 20)) for i in range(n)]
        t=time.perf_counter(); merge_sort_parcels(items); sort_ms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); knapsack_dp(items, 100); dp_ms=(time.perf_counter()-t)*1000
        rows.append({"parcels":n,"merge_sort_ms":sort_ms,"knapsack_dp_ms":dp_ms})
    return rows

def main():
    parser=argparse.ArgumentParser(description="CourierIQ courier planning prototype")
    parser.add_argument("--parcels", type=Path, default=Path("data/parcels.csv"))
    parser.add_argument("--edges", type=Path, default=Path("data/edges.csv"))
    parser.add_argument("--depot", default="DEPOT")
    parser.add_argument("--capacity", type=float, default=25.0)
    parser.add_argument("--benchmark", action="store_true")
    args=parser.parse_args()
    if args.benchmark:
        print(json.dumps(benchmark(), indent=2)); return
    result=run_planner(args.parcels,args.edges,args.depot,args.capacity)
    print_report(result,args.capacity)

if __name__=="__main__": main()
