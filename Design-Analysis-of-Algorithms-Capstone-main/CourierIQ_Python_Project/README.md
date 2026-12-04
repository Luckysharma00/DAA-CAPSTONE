# CourierIQ — Intelligent Courier Planning System

## Overview
CourierIQ is an integrated Python prototype that prioritizes parcels, selects a high-value feasible load, computes road-network shortest paths, approximates a multi-stop delivery tour, and measures algorithm runtimes.

## Requirements
- Python 3.9+
- Core planner uses only the Python standard library.
- Optional charts: `pip install -r requirements.txt`

## Run
From this project folder:

```bash
python courier_planner.py
```

Change vehicle capacity or input files:

```bash
python courier_planner.py --capacity 25
python courier_planner.py --parcels data/parcels.csv --edges data/edges.csv --depot DEPOT
python courier_planner.py --benchmark
```

Generate the runtime chart (requires matplotlib):

```bash
python benchmark.py
```

## Input formats
`data/parcels.csv`: `parcel_id,destination,weight_kg,priority,deadline_hour`

`data/edges.csv`: `from,to,distance_km` — undirected roads; all distances must be non-negative. Every delivery destination must be connected to the depot.

## Algorithms and complexity
1. **Merge sort** — orders by earliest deadline, then descending priority, then parcel ID. Time: O(n log n).
2. **0/1 knapsack DP** — maximizes summed priority under vehicle capacity. Capacity is discretized to 0.1 kg. Time: O(nC), space: O(nC), where C is capacity in 0.1 kg units.
3. **Dijkstra** — adjacency-list graph with a min-heap. Typical complexity O((V+E) log V).
4. **Nearest-neighbour TSP approximation** — repeatedly visits the closest unvisited selected destination using Dijkstra road distances, then returns to depot. This is a heuristic and does not guarantee the optimal tour.
5. **Benchmarking** — `time.perf_counter()` records sorting, knapsack and route-planning time. `benchmark.py` tests sorting and DP at increasing parcel counts and plots their runtimes.

## Design pipeline
CSV inputs → merge-sort parcel priorities → knapsack packing decision → selected delivery destinations → Dijkstra shortest paths → nearest-neighbour route → runtime report.

## Assumptions / limitations
- Roads are undirected and have non-negative distances.
- Parcel priority is an integer score; larger means more important.
- Knapsack optimizes priority score, not deadline feasibility. Deadline is used for ordering only.
- The route is planned for selected parcels only; multiple parcels at the same destination are served in one stop.
- Weights are rounded to 0.1 kg for DP.
- This prototype uses static sample road distances, not live maps, traffic, time windows or vehicle dimensions.
- For production use: add time-window constraints, multiple vehicles, fragile-item constraints, live traffic, and a stronger TSP solver (2-opt / local search / OR-Tools).

## Project files
- `courier_planner.py` — complete application
- `benchmark.py` — benchmark and chart generator
- `data/` — sample parcel and road-edge datasets
- `outputs/` — generated runtime chart and benchmark CSV
- `screenshots/` — sample terminal output capture
- `REPORT.md` — phase-wise project report
