import heapq
from collections import defaultdict
from typing import Dict, List, Tuple

def dijkstra(graph: Dict[int, List[Tuple[int, float]]], source: int) -> Dict[int, float]:
    """
    Computes the shortest distances from the source node to all other nodes in a graph using Dijkstra's algorithm.

    Parameters:
    - graph: A dictionary where keys are node identifiers and values are lists of tuples (neighbor, weight).
    - source: The starting node identifier.

    Returns:
    A dictionary mapping node identifiers to their shortest distance from the source.
    """
    # Initialize distances
    distances: Dict[int, float] = {node: float('inf') for node in graph}
    distances[source] = 0.0

    # Priority queue will hold pairs of (distance, node)
    priority_queue: List[Tuple[float, int]] = [(0.0, source)]
    finalized = {node: False for node in graph}  # Keep track of finalized distances

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if finalized[current_node]:  # If this node has been finalized, skip it
            continue
        
        finalized[current_node] = True  # Mark the node as finalized

        # Check each neighbor of the current node
        for neighbor, weight in graph[current_node]:
            new_distance = current_distance + weight

            # If a shorter path to the neighbor is found
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                heapq.heappush(priority_queue, (new_distance, neighbor))

    return distances  # Return distances directly