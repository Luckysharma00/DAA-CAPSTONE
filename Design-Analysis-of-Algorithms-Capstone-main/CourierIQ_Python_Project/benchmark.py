from pathlib import Path
import csv, time, random
import matplotlib.pyplot as plt
from courier_planner import Parcel, merge_sort_parcels, knapsack_dp

def main():
    rng=random.Random(21)
    records=[]
    sizes=[10,25,50,100,200,350]
    for n in sizes:
        items=[Parcel(f"P{i}",f"N{i%30}",rng.uniform(.5,8),rng.randint(1,25),rng.randint(9,20)) for i in range(n)]
        t=time.perf_counter(); merge_sort_parcels(items); sort_ms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); knapsack_dp(items,100); dp_ms=(time.perf_counter()-t)*1000
        records.append((n,sort_ms,dp_ms))
    out=Path("outputs"); out.mkdir(exist_ok=True)
    with (out/"benchmark.csv").open("w",newline="") as f:
        w=csv.writer(f); w.writerow(["parcel_count","merge_sort_ms","knapsack_dp_ms"]); w.writerows(records)
    plt.figure(figsize=(8,5))
    plt.plot(sizes,[r[1] for r in records],marker="o",label="Merge sort")
    plt.plot(sizes,[r[2] for r in records],marker="s",label="0/1 Knapsack DP")
    plt.xlabel("Number of parcels"); plt.ylabel("Runtime (milliseconds)")
    plt.title("CourierIQ — Algorithm Runtime Comparison"); plt.grid(True,alpha=.3); plt.legend(); plt.tight_layout()
    plt.savefig(out/"runtime_chart.png",dpi=160); print("Saved outputs/runtime_chart.png and outputs/benchmark.csv")
if __name__=="__main__": main()
