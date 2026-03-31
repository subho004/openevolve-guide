import random
from typing import Dict, List, Tuple

Graph = Dict[int, List[Tuple[int, float]]]


def generate_graph(n_nodes: int = 20, density: float = 0.2, max_weight: int = 20) -> Graph:
    """Generate a random weighted directed graph as adjacency dict."""
    graph = {i: [] for i in range(n_nodes)}
    for i in range(n_nodes):
        for j in range(n_nodes):
            if i == j:
                continue
            if random.random() < density:
                w = float(random.randint(1, max_weight))
                graph[i].append((j, w))
    return graph


def generate_test_cases(count: int = 20, n_min: int = 5, n_max: int = 50) -> List[Tuple[Graph, int]]:
    cases = []
    for _ in range(count):
        n = random.randint(n_min, n_max)
        density = random.random() * 0.4 + 0.05
        g = generate_graph(n, density)
        src = random.randint(0, n - 1)
        cases.append((g, src))
    return cases
