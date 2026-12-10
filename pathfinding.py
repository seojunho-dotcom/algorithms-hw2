"""BFS / Dijkstra / A* (격자 지도용, 같은 기준으로 비교하기 위한 구현)

graph : 인접 리스트. graph[u] = [(v, w), ...]  (u, v 는 0..N-1 정수 인덱스)
공통 반환값(dict):
    success   : 목표 도달 여부
    path      : 시작~목표 노드 리스트 (실패 시 [])
    cost      : 경로 비용 = 칸 이동 횟수 (실패 시 inf)
    expanded  : 큐/힙에서 꺼내 실제로 확장한 노드 수 (목표를 꺼낸 것도 포함)
    generated : 큐/힙에 넣은 횟수 (시작 노드 포함)
trace 에 리스트를 넘기면 확장 순서를 기록한다 (시각화용, 시간 측정 때는 None).
"""
import heapq
import math
from collections import deque

INF = math.inf


def _result(dist, prev, goal, expanded, generated):
    if dist[goal] == INF:
        return {"success": False, "path": [], "cost": INF,
                "expanded": expanded, "generated": generated}
    path = []
    cur = goal
    while cur != -1:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return {"success": True, "path": path, "cost": dist[goal],
            "expanded": expanded, "generated": generated}


def bfs_shortest_path(graph, start, goal, trace=None):
    n = len(graph)
    dist = [INF] * n
    prev = [-1] * n
    dist[start] = 0
    q = deque([start])
    expanded, generated = 0, 1

    while q:
        u = q.popleft()
        expanded += 1
        if trace is not None:
            trace.append(u)
        if u == goal:
            break
        for v, _w in graph[u]:
            if dist[v] == INF:          # 방문 표시 겸용
                dist[v] = dist[u] + 1   # BFS는 간선 개수(=칸 수)를 비용으로 본다
                prev[v] = u
                q.append(v)
                generated += 1
    return _result(dist, prev, goal, expanded, generated)


def dijkstra(graph, start, goal, trace=None):
    n = len(graph)
    dist = [INF] * n
    prev = [-1] * n
    dist[start] = 0
    pq = [(0, start)]
    expanded, generated = 0, 1

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:                 # 오래된 항목은 건너뜀
            continue
        expanded += 1
        if trace is not None:
            trace.append(u)
        if u == goal:
            break
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(pq, (nd, v))
                generated += 1
    return _result(dist, prev, goal, expanded, generated)


def a_star(graph, start, goal, heuristic, trace=None):
    """heuristic(u) -> 목표까지의 예상 비용.

    동점 처리: f 가 같으면 h 가 작은 쪽(= g 가 큰 쪽, 목표에 더 가까운 쪽)을 먼저 꺼낸다.
    """
    n = len(graph)
    dist = [INF] * n
    prev = [-1] * n
    dist[start] = 0
    h0 = heuristic(start)
    pq = [(h0, h0, 0, start)]           # (f, h, g, node)
    expanded, generated = 0, 1

    while pq:
        _f, _h, g, u = heapq.heappop(pq)
        if g > dist[u]:
            continue
        expanded += 1
        if trace is not None:
            trace.append(u)
        if u == goal:
            break
        for v, w in graph[u]:
            ng = g + w
            if ng < dist[v]:
                dist[v] = ng
                prev[v] = u
                h = heuristic(v)
                heapq.heappush(pq, (ng + h, h, ng, v))
                generated += 1
    return _result(dist, prev, goal, expanded, generated)


def manhattan_heuristic(width, goal):
    """4방향, 칸 비용 1 에서 허용적(admissible)이면서 일관적(consistent)인 휴리스틱."""
    gr, gc = divmod(goal, width)

    def h(u):
        r, c = divmod(u, width)
        return abs(r - gr) + abs(c - gc)
    return h
