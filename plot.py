"""results/results.csv -> 그래프(PNG). 사용법: python plot.py"""
import csv
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RES = "results"
ALGOS = ["BFS", "Dijkstra", "A*"]
COLORS = {"BFS": "#4c78a8", "Dijkstra": "#f58518", "A*": "#54a24b"}


def load():
    with open(os.path.join(RES, "results.csv")) as f:
        return list(csv.DictReader(f))


def median_by(rows, key_fn, value):
    d = defaultdict(list)
    for r in rows:
        d[key_fn(r)].append(float(r[value]))
    return {k: statistics.median(v) for k, v in d.items()}


def random_lines(rows, value, ylabel, fname, log=True):
    rows = [r for r in rows if r["map_type"] == "random"]
    med = median_by(rows, lambda r: (r["algo"], int(r["size"]), float(r["density"])), value)
    sizes = sorted({k[1] for k in med})
    dens = sorted({k[2] for k in med})
    fig, axes = plt.subplots(1, len(dens), figsize=(12, 3.8), sharey=True)
    for ax, d in zip(axes, dens):
        for a in ALGOS:
            ax.plot(sizes, [med[(a, s, d)] for s in sizes], marker="o",
                    label=a, color=COLORS[a])
        ax.set_title(f"obstacle {int(d * 100)}%")
        ax.set_xlabel("grid size (N x N)")
        ax.set_xticks(sizes)
        if log:
            ax.set_yscale("log")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel(ylabel)
    axes[0].legend()
    fig.suptitle(f"Random maps: {ylabel} (median over maps)")
    fig.tight_layout()
    fig.savefig(os.path.join(RES, fname), dpi=150)
    plt.close(fig)


def structured_bars(rows, value, ylabel, fname):
    rows = [r for r in rows if r["map_type"] in ("maze", "open", "u_trap")]
    med = median_by(rows, lambda r: (r["map_type"], int(r["size"]), r["algo"]), value)
    groups = sorted({(k[0], k[1]) for k in med})
    fig, ax = plt.subplots(figsize=(12, 4))
    w = 0.27
    for i, a in enumerate(ALGOS):
        ax.bar([x + (i - 1) * w for x in range(len(groups))],
               [med[(g[0], g[1], a)] for g in groups], w, label=a, color=COLORS[a])
    ax.set_xticks(range(len(groups)))
    ax.set_xticklabels([f"{g[0]}\n{g[1]}" for g in groups])
    ax.set_yscale("log")
    ax.set_ylabel(ylabel)
    ax.set_title(f"Structured maps: {ylabel}")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(RES, fname), dpi=150)
    plt.close(fig)


def astar_ratio(rows, fname):
    """A* 확장 노드 수 / Dijkstra 확장 노드 수 (1보다 작을수록 A* 가 유리)."""
    by = defaultdict(dict)
    for r in rows:
        by[(r["map_type"], r["size"], r["density"], r["seed"])][r["algo"]] = float(r["expanded"])
    d = defaultdict(list)
    for (mt, size, dens, _), v in by.items():
        d[(mt, int(size), dens)].append(v["A*"] / v["Dijkstra"])
    keys = sorted(d)
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.bar(range(len(keys)), [statistics.median(d[k]) for k in keys], color=COLORS["A*"])
    ax.axhline(1.0, color="gray", ls="--")
    ax.set_xticks(range(len(keys)))
    ax.set_xticklabels([f"{k[0]}\n{k[1]}\n{('%d%%' % round(float(k[2]) * 100)) if k[2] != '' else ''}"
                        for k in keys], fontsize=7)
    ax.set_ylabel("expanded(A*) / expanded(Dijkstra)")
    ax.set_title("A* vs Dijkstra: ratio of expanded nodes (median)")
    fig.tight_layout()
    fig.savefig(os.path.join(RES, fname), dpi=150)
    plt.close(fig)


def main():
    rows = load()
    random_lines(rows, "time_us", "time (us, log)", "fig_time_random.png")
    random_lines(rows, "expanded", "expanded nodes (log)", "fig_expanded_random.png")
    structured_bars(rows, "expanded", "expanded nodes (log)", "fig_expanded_structured.png")
    structured_bars(rows, "time_us", "time (us, log)", "fig_time_structured.png")
    astar_ratio(rows, "fig_ratio_astar_dijkstra.png")
    print("saved figures in", RES)


if __name__ == "__main__":
    main()
