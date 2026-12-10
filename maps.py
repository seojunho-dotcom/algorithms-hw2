"""지도 생성기. 모든 지도는 시드로 재현 가능하다. (random.Random 의 random()/randrange() 만 사용)

grid : 2차원 리스트, 0 = 빈 칸, 1 = 벽.  노드 인덱스 = r * W + c
"""
import random

from pathfinding import bfs_shortest_path


def to_graph(grid):
    """격자 -> 인접 리스트 (상·하·좌·우, 비용 1). 시간 측정에는 포함하지 않는다."""
    H, W = len(grid), len(grid[0])
    graph = [[] for _ in range(H * W)]
    for r in range(H):
        for c in range(W):
            if grid[r][c]:
                continue
            u = r * W + c
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < H and 0 <= nc < W and not grid[nr][nc]:
                    graph[u].append((nr * W + nc, 1))
    return graph


def random_map(size, density, seed, max_tries=1000):
    """무작위 벽 지도. 시작·목표는 맨해튼 거리가 충분히 먼 빈 칸 둘.
    도달 불가능하면 버리고 다시 뽑으며, 버린 횟수(rejected)를 함께 돌려준다."""
    rng = random.Random(seed)
    min_dist = size  # (H-1)+(W-1) 의 약 절반
    rejected = 0
    for _ in range(max_tries):
        grid = [[1 if rng.random() < density else 0 for _ in range(size)]
                for _ in range(size)]
        open_cells = [(r, c) for r in range(size) for c in range(size) if not grid[r][c]]
        if len(open_cells) < 2:
            rejected += 1
            continue
        for _ in range(50):
            (sr, sc), (gr, gc) = rng.choice(open_cells), rng.choice(open_cells)
            if abs(sr - gr) + abs(sc - gc) >= min_dist:
                break
        else:
            rejected += 1
            continue
        graph = to_graph(grid)
        s, g = sr * size + sc, gr * size + gc
        if bfs_shortest_path(graph, s, g)["success"]:
            return grid, s, g, rejected
        rejected += 1
    raise RuntimeError(f"도달 가능한 지도를 못 만듦 (size={size}, density={density})")


def maze_map(size, seed, braid=0.1):
    """미로 (size 는 홀수). 완전 미로에서 벽 일부(braid 비율)를 더 허물어 우회로를 만든다."""
    assert size % 2 == 1
    rng = random.Random(seed)
    grid = [[1] * size for _ in range(size)]
    grid[1][1] = 0
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        nxt = [(r + dr, c + dc, dr, dc) for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
               if 0 < r + dr < size - 1 and 0 < c + dc < size - 1 and grid[r + dr][c + dc]]
        if not nxt:
            stack.pop()
            continue
        nr, nc, dr, dc = nxt[rng.randrange(len(nxt))]
        grid[r + dr // 2][c + dc // 2] = 0
        grid[nr][nc] = 0
        stack.append((nr, nc))
    for r in range(1, size - 1):           # 벽 일부 제거 (루프 생성)
        for c in range(1, size - 1):
            if grid[r][c] and rng.random() < braid:
                if (grid[r - 1][c] == 0 and grid[r + 1][c] == 0) or \
                   (grid[r][c - 1] == 0 and grid[r][c + 1] == 0):
                    grid[r][c] = 0
    return grid, 1 * size + 1, (size - 2) * size + (size - 2)


def open_map(size):
    """장애물 없는 빈 지도: 시작 왼쪽 위, 목표 오른쪽 아래."""
    grid = [[0] * size for _ in range(size)]
    return grid, 0, (size - 1) * size + (size - 1)


def u_trap_map(size):
    """휴리스틱이 속는 지도: 목표가 동쪽으로만 열린 U자 벽 안쪽에 있고, 시작은 서쪽이다."""
    grid = [[0] * size for _ in range(size)]
    mid, k = size // 2, size // 5
    col, arm = int(size * 0.7), max(2, size // 8)
    for r in range(mid - k, mid + k + 1):
        grid[r][col] = 1                    # 세로 벽 (서쪽을 막음)
    for c in range(col, col + arm + 1):
        grid[mid - k][c] = 1                # 위쪽 팔
        grid[mid + k][c] = 1                # 아래쪽 팔
    return grid, mid * size + 2, mid * size + col + arm // 2 + 1
