"""Dijkstra's algorithm implementation.

Dijkstra is the standard weighted shortest-path algorithm for graphs whose edge
costs are all non-negative. In this project, the cost of moving into a node is
that node's displayed weight.
"""

import heapq
import time

from algorithms.base import register_algorithm
from algorithms.common import reconstruct_path
from grid import Grid
from models import GridPosition, SearchStats


@register_algorithm("Dijkstra")
def dijkstra_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for a Dijkstra run."""
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    start = grid.start
    end = grid.end

    # Heap entries are (best known cost, tie-breaker, node).
    frontier: list[tuple[int, int, GridPosition]] = [(0, 0, start)]
    came_from: dict[GridPosition, GridPosition] = {}
    distances: dict[GridPosition, int] = {start: 0}
    visited: set[GridPosition] = set()
    counter = 0

    stats.peak_frontier_size = 1

    while frontier:
        current_cost, _, current = heapq.heappop(frontier)

        # Skip stale heap entries that refer to nodes already finalized.
        if current in visited:
            continue

        visited.add(current)
        yield ("finalize", current)

        if current != start:
            stats.visited_count += 1
            yield ("visit", current)

        if current == end:
            path = reconstruct_path(came_from, end)
            stats.path_steps = len(path)
            stats.path_cost = current_cost
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = True
            yield ("path", path)
            return

        for neighbor in grid.neighbors(current):
            move_cost = grid.get_weight(neighbor)
            new_cost = current_cost + move_cost
            discovered_before = neighbor in distances

            if new_cost < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_cost
                came_from[neighbor] = current

                yield (
                    "cost_update",
                    {
                        "position": neighbor,
                        "cost": new_cost,
                        "predecessor": current,
                        "improved": discovered_before,
                    },
                )

                counter += 1
                heapq.heappush(frontier, (new_cost, counter, neighbor))
                stats.peak_frontier_size = max(stats.peak_frontier_size, len(frontier))

                if neighbor != end:
                    yield ("frontier", neighbor)

    stats.runtime_ms = (time.perf_counter() - start_time) * 1000
    stats.found_path = False
