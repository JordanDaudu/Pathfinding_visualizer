"""Greedy Best-First Search implementation.

This algorithm expands the node that looks closest to the goal according to the
heuristic alone. Unlike A*, it does not combine the heuristic with the path cost
so far, which makes it more aggressive but not optimal.

In this project:
- priority = Manhattan distance to the goal
- actual path cost is still measured for the final path
- weights do not affect node selection
"""

import heapq
import time

from algorithms.base import register_algorithm
from algorithms.common import calculate_path_cost, manhattan_distance, reconstruct_path
from grid import Grid
from models import GridPosition, SearchStats


@register_algorithm("Greedy Best-First")
def greedy_best_first_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for Greedy Best-First Search.

    The algorithm always expands the cell with the smallest heuristic estimate
    to the goal. It records predecessor links so the final path can be rebuilt.

    Notes:
    - This is not an optimal algorithm.
    - It ignores traversal weights when deciding what to explore next.
    - The final reported path cost is still calculated using the real cell weights.
    """
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    start = grid.start
    end = grid.end

    frontier: list[tuple[int, int, GridPosition]] = []
    came_from: dict[GridPosition, GridPosition] = {}
    discovered: set[GridPosition] = {start}
    visited: set[GridPosition] = set()
    step_depth: dict[GridPosition, int] = {start: 0}

    counter = 0
    start_priority = manhattan_distance(start, end)
    heapq.heappush(frontier, (start_priority, counter, start))
    stats.peak_frontier_size = 1

    while frontier:
        _, _, current = heapq.heappop(frontier)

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
            stats.path_cost = calculate_path_cost(grid, path)
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = True
            yield ("path", path)
            return

        for neighbor in grid.neighbors(current):
            if neighbor in visited:
                continue

            heuristic_cost = manhattan_distance(neighbor, end)
            discovered_before = neighbor in discovered

            if not discovered_before:
                discovered.add(neighbor)
                came_from[neighbor] = current
                step_depth[neighbor] = step_depth[current] + 1

                yield (
                    "cost_update",
                    {
                        "position": neighbor,
                        # For the debug overlay, we expose the discovered step depth.
                        # Greedy is not weight-aware, so this is NOT a shortest-cost guarantee.
                        "cost": step_depth[neighbor],
                        "predecessor": current,
                        "improved": False,
                    },
                )

                counter += 1
                heapq.heappush(frontier, (heuristic_cost, counter, neighbor))
                stats.peak_frontier_size = max(stats.peak_frontier_size, len(frontier))

                if neighbor != end:
                    yield ("frontier", neighbor)

    stats.runtime_ms = (time.perf_counter() - start_time) * 1000
    stats.found_path = False