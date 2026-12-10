"""탐색이 퍼지는 모습을 이미지로 저장 (보고서 캡처용). 사용법: python visualize.py"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

from maps import maze_map, random_map, to_graph, u_trap_map
from pathfinding import a_star, bfs_shortest_path, dijkstra, manhattan_heuristic

CASES = [
    ("random 50x50, 25% walls", lambda: random_map(50, 0.25, 2026)[:3]),
    ("maze 51x51", lambda: maze_map(51, 2026)),
    ("u_trap 50x50", lambda: u_trap_map(50)),
]


def draw(ax, grid, order, path, s, g, title):
    H, W = len(grid), len(grid[0])
    img = np.full((H, W), np.nan)                    # 아직 확장 안 한 칸 = NaN (연회색)
    for i, u in enumerate(order):
        img[u // W, u % W] = i / max(1, len(order) - 1)  # 확장 순서 0(처음)~1(마지막)
    cmap = plt.get_cmap("viridis_r").copy()
    cmap.set_bad("#eeeeee")
    ax.imshow(img, cmap=cmap, vmin=0, vmax=1, interpolation="nearest")
    wall = np.where(np.array(grid) == 1, 1.0, np.nan)
    ax.imshow(wall, cmap=ListedColormap(["black"]), interpolation="nearest")
    ys, xs = zip(*[divmod(u, W) for u in path]) if path else ([], [])
    ax.plot(xs, ys, color="red", lw=1.5)
    ax.scatter([s % W, g % W], [s // W, g // W], c=["white", "magenta"], edgecolors="k", zorder=5)
    ax.set_title(f"{title}\nexpanded={len(order)}", fontsize=9)
    ax.set_xticks([]); ax.set_yticks([])


def main():
    os.makedirs("results", exist_ok=True)
    for idx, (name, make) in enumerate(CASES):
        grid, s, g = make()
        graph, W = to_graph(grid), len(grid[0])
        h = manhattan_heuristic(W, g)
        fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
        for ax, (label, fn) in zip(axes, [
            ("BFS", lambda t: bfs_shortest_path(graph, s, g, trace=t)),
            ("Dijkstra", lambda t: dijkstra(graph, s, g, trace=t)),
            ("A*", lambda t: a_star(graph, s, g, h, trace=t)),
        ]):
            trace = []
            res = fn(trace)
            draw(ax, grid, trace, res["path"], s, g, f"{label} (path={res['cost']})")
        fig.suptitle(f"{name}  (white=start, magenta=goal, red=path, yellow=early, purple=late, gray=not expanded)")
        fig.tight_layout(rect=(0, 0, 1, 0.94))
        fig.savefig(f"results/expansion_{idx + 1}.png", dpi=130)
        plt.close(fig)
    print("saved results/expansion_*.png")


if __name__ == "__main__":
    main()
