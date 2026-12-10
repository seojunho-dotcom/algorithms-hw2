"""작은 예제로 세 알고리즘을 눈으로 확인 (기존 6노드 예제를 격자로 바꾼 버전)."""
from maps import to_graph
from pathfinding import a_star, bfs_shortest_path, dijkstra, manhattan_heuristic

MAP = ["S.#....",
       ".##.##.",
       "...#...",
       ".#...#G"]


def main():
    grid = [[1 if ch == "#" else 0 for ch in row] for row in MAP]
    H, W = len(grid), len(grid[0])
    s = next(r * W + c for r in range(H) for c in range(W) if MAP[r][c] == "S")
    g = next(r * W + c for r in range(H) for c in range(W) if MAP[r][c] == "G")
    graph = to_graph(grid)
    for name, res in [("BFS", bfs_shortest_path(graph, s, g)),
                      ("Dijkstra", dijkstra(graph, s, g)),
                      ("A*", a_star(graph, s, g, manhattan_heuristic(W, g)))]:
        print(f"{name:9s} cost={res['cost']}  expanded={res['expanded']}  generated={res['generated']}")
        print("          path:", [divmod(u, W) for u in res["path"]])


if __name__ == "__main__":
    main()
