import random
import copy
from typing import List, Dict
from .llm_gen import generate_candidate
from .evaluator import score_candidate
from concurrent.futures import ThreadPoolExecutor


def _initial_population(size: int = 5):
    pop = []
    # create a diverse initial population: wrapper, inline optimized, and mutated variants
    wrapper = """from open_evolve.ground_truth import dijkstra_ref\ndef dijkstra(graph, source):\n    return dijkstra_ref(graph, source)"""
    inline = """def dijkstra(graph, source):\n    import heapq\n    n = len(graph)\n    dist = [float('inf')] * n\n    dist[source] = 0.0\n    pq = [(0.0, source)]\n    while pq:\n        d,u = heapq.heappop(pq)\n        if d != dist[u]:\n            continue\n        for v,w in graph[u]:\n            nd = d + w\n            if nd < dist[v]:\n                dist[v] = nd\n                heapq.heappush(pq, (nd, v))\n    return {i: dist[i] for i in range(n)}"""
    pop.append(wrapper)
    pop.append(inline)
    # fill remaining with generated/mutated variants
    for _ in range(max(0, size - 2)):
        parent = random.choice([wrapper, inline])
        pop.append(generate_candidate(prev_code=parent))
    random.shuffle(pop)
    return pop


def _mutate(code: str) -> str:
    # small textual random mutations
    return generate_candidate(prev_code=code)


def evolve(test_cases, generations: int = 8, population: int = 5, keep_top: int = 2):
    pop = _initial_population(population)
    history = []
    for gen in range(generations):
        # evaluate population in parallel threads (safe because worker uses processes)
        scored = []
        with ThreadPoolExecutor(max_workers=min(8, len(pop))) as ex:
            futures = [ex.submit(score_candidate, code, test_cases) for code in pop]
            for f, code in zip(futures, pop):
                s, info = f.result()
                scored.append((s, code, info))
        scored.sort(key=lambda x: x[0], reverse=True)
        history.append(scored)
        best = scored[0]
        print(f"Gen {gen}: best score={best[0]} (runtime={best[2].get('runtime')}, peak={best[2].get('peak_bytes')})")
        # Elitism
        new_pop = [c for (_, c, _) in scored[:keep_top]]
        # Fill rest by mutating best candidates
        while len(new_pop) < population:
            parent = random.choice(scored[:keep_top])[1]
            child = _mutate(parent)
            new_pop.append(child)
        pop = new_pop
    # final scoring
    final_scored = [(score_candidate(c, test_cases)[0], c) for c in pop]
    final_scored.sort(key=lambda x: x[0], reverse=True)
    best_score, best_code = final_scored[0]
    return best_score, best_code, history
