# CourierIQ — Final Project Report

## Meaningful title
**CourierIQ: Intelligent Courier Route Optimization and Dynamic Parcel Packing System**

## Abstract
CourierIQ models a courier delivery operation as two connected optimization tasks: selecting parcels that fit a vehicle's weight capacity and routing the vehicle through the selected delivery points. It combines sorting, dynamic programming, graph shortest paths, a TSP approximation and runtime measurement in one Python application.

## Phase 1 — Courier problem design and planning
A parcel is represented by a unique ID, destination node, weight, priority score and delivery deadline. The road network is an undirected weighted graph represented by an adjacency list. Each edge stores a non-negative distance in kilometres. The depot is the route start and end node.

**Integrated flow:** parcel CSV → merge sort → 0/1 knapsack → selected destinations → Dijkstra shortest paths → nearest-neighbour tour → runtime report.

## Phase 2 — Package prioritization and box filling
A stable merge sort orders parcels by earliest deadline, then descending priority, then parcel ID. The 0/1 knapsack dynamic-programming table chooses a subset whose total weight does not exceed vehicle capacity while maximizing the sum of priority scores. A parcel is either selected once or deferred. Weight is represented in 0.1 kg units to support decimal input.

## Phase 3 — Route maker and graph processing
The road network uses an adjacency list. Dijkstra's algorithm computes shortest road distances and predecessor links from a source. The overall tour uses nearest-neighbour approximation: from the depot, repeatedly choose the closest unvisited selected destination using Dijkstra road distances, then return to the depot. The application prints each leg's shortest path and distance, as well as the complete tour length.

## Phase 4 — Performance testing and optimization
The application measures sorting, knapsack and route-planning components with `time.perf_counter()`. The optional benchmark script increases parcel counts and writes `outputs/benchmark.csv` plus `outputs/runtime_chart.png`. Runtime depends on hardware and Python version; therefore measured values are generated on the machine running the project, not hard-coded into this report.

**Expected trends:** merge sort grows approximately as O(n log n). Knapsack DP grows as O(nC), where C is capacity in 0.1 kg units; it is strongly affected by capacity as well as parcel count. Dijkstra with a binary heap is approximately O((V+E) log V) per source. The nearest-neighbour route invokes shortest-path calculations from successive current stops.

## Phase 5 — Final report and demonstration
Run `python courier_planner.py` to demonstrate the supplied sample. The terminal report includes sorted parcels, selected/deferred packing lists, route sequence, individual road paths, total route distance and measured component runtimes. Run `python benchmark.py` to create the runtime chart and CSV.

## Testing and correctness checks
- Capacity feasibility: selected parcel weight must be less than or equal to the configured capacity.
- 0/1 selection: each parcel ID appears at most once in the selected set.
- Route closure: the route starts and ends at the depot.
- Route connectivity: every reported leg is reconstructed from graph edges by Dijkstra.
- Distance calculation: total tour distance equals the sum of leg distances.
- Sorting: deadlines are non-decreasing; ties use descending priority.

## Future improvements
Add delivery time windows to packing feasibility, multiple vehicles, vehicle volume and compartment constraints, one-way roads, live traffic, geospatial road data, route improvement with 2-opt, and a benchmark suite that separately varies graph vertices/edges and knapsack capacity.

## Conclusion
The prototype demonstrates how several core data-structure and algorithm techniques can work together in a practical planning workflow. Dynamic programming makes a capacity-constrained packing decision, while graph algorithms and an approximation heuristic produce a feasible delivery tour. Runtime instrumentation supports empirical comparison and future optimization.
