"""벤치마크: 세 알고리즘을 같은 지도·같은 시작/목표에서 실행해 results/results.csv 에 저장한다.

사용법:  python benchmark.py [--maps 30] [--reps 5] [--seed 2026] [--out results/results.csv]
측정 원칙
  - 격자 -> 그래프 변환, 휴리스틱 준비 시간은 제외하고 알고리즘 호출만 잰다.
  - 알고리즘마다 워밍업 1회 후 reps 번 반복, 중앙값(time_us)을 기록한다.
  - 세 알고리즘의 경로 비용이 다르면 즉시 오류를 낸다(정확성 검증).
"""
import argparse
import csv
import gc
import os
import statistics
import time

from maps import maze_map, open_map, random_map, to_graph, u_trap_map
from pathfinding import a_star, bfs_shortest_path, dijkstra, manhattan_heuristic

SIZES = (20, 50, 100)
DENSITIES = (0.15, 0.25, 0.35)
MAZE_SIZES = (21, 51, 101)
FIELDS = ["map_type", "size", "density", "seed", "algo", "success",
          "path_len", "expanded", "generated", "time_us"]


def time_median_us(fn, reps):
    fn()  # warm-up
    gc.disable()
    try:
        times = []
        for _ in range(reps):
            t0 = time.perf_counter_ns()
            res = fn()
            times.append(time.perf_counter_ns() - t0)
    finally:
        gc.enable()
    return res, statistics.median(times) / 1000.0


def run_case(rows, map_type, size, density, seed, grid, s, g, reps):
    W = len(grid[0])
    graph = to_graph(grid)
    h = manhattan_heuristic(W, g)
    algos = {
        "BFS": lambda: bfs_shortest_path(graph, s, g),
        "Dijkstra": lambda: dijkstra(graph, s, g),
        "A*": lambda: a_star(graph, s, g, h),
    }
    costs = set()
    for name, fn in algos.items():
        res, t_us = time_median_us(fn, reps)
        costs.add(res["cost"])
        rows.append({"map_type": map_type, "size": size, "density": density,
                     "seed": seed, "algo": name, "success": int(res["success"]),
                     "path_len": res["cost"], "expanded": res["expanded"],
                     "generated": res["generated"], "time_us": round(t_us, 2)})
    if len(costs) != 1:
        raise AssertionError(f"경로 비용 불일치: {map_type} size={size} seed={seed} {costs}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--maps", type=int, default=30, help="조건별 지도 개수")
    ap.add_argument("--reps", type=int, default=5, help="지도 하나당 시간 반복 횟수")
    ap.add_argument("--seed", type=int, default=2026, help="기준 시드")
    ap.add_argument("--out", default="results/results.csv")
    args = ap.parse_args()
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    rows, rejects = [], []
    for size in SIZES:
        for density in DENSITIES:
            for i in range(args.maps):
                seed = args.seed + size * 10000 + int(density * 100) * 100 + i
                grid, s, g, rej = random_map(size, density, seed)
                rejects.append((size, density, seed, rej))
                run_case(rows, "random", size, density, seed, grid, s, g, args.reps)
            print(f"random {size}x{size} density={density} done")
    for size in MAZE_SIZES:
        for i in range(args.maps):
            seed = args.seed + size * 10000 + i
            grid, s, g = maze_map(size, seed)
            run_case(rows, "maze", size, "", seed, grid, s, g, args.reps)
        print(f"maze {size}x{size} done")
    for size in SIZES:
        grid, s, g = open_map(size)
        run_case(rows, "open", size, 0, "", grid, s, g, args.reps)
        grid, s, g = u_trap_map(size)
        run_case(rows, "u_trap", size, "", "", grid, s, g, args.reps)
    print("open / u_trap done")

    with open(args.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    rej_path = os.path.join(os.path.dirname(args.out) or ".", "rejects.csv")
    with open(rej_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["size", "density", "seed", "rejected_before_success"])
        w.writerows(rejects)
    print(f"saved {len(rows)} rows -> {args.out}")


if __name__ == "__main__":
    main()
