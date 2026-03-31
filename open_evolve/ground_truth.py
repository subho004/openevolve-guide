import heapq
from typing import Dict, List, Tuple

Graph = Dict[int, List[Tuple[int, float]]]


def dijkstra_ref(graph: Graph, source: int):
    n = len(graph)
    dist = {v: float('inf') for v in graph}
    dist[source] = 0.0
    pq = [(0.0, source)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in graph[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist
