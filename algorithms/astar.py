"""A* implementation.

A* combines Dijkstra's accumulated cost with a heuristic estimate to the goal.
Here the heuristic is Manhattan distance because movement is limited to four
cardinal directions.
"""

import heapq
import time

from algorithms.base import register_algorithm
from algorithms.common import manhattan_distance, reconstruct_path
from grid import Grid
from models import GridPosition, SearchStats


@register_algorithm("A*")
def astar_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for an A* run."""
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    start = grid.start
    end = grid.end

    open_heap: list[tuple[int, int, GridPosition]] = []
    counter = 0

    # g_score = cost from start to this node.
    g_score: dict[GridPosition, int] = {start: 0}
    came_from: dict[GridPosition, GridPosition] = {}
    closed_set: set[GridPosition] = set()

    start_f_score = manhattan_distance(start, end)
    heapq.heappush(open_heap, (start_f_score, counter, start))
    stats.peak_frontier_size = 1

    while open_heap:
        _, _, current = heapq.heappop(open_heap)

        if current in closed_set:
            continue

        closed_set.add(current)
        yield ("finalize", current)

        if current != start:
            stats.visited_count += 1
            yield ("visit", current)

        if current == end:
            path = reconstruct_path(came_from, end)
            stats.path_steps = len(path)
            stats.path_cost = g_score[end]
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = True
            yield ("path", path)
            return

        for neighbor in grid.neighbors(current):
            if neighbor in closed_set:
                continue

            tentative_g_score = g_score[current] + grid.get_weight(neighbor)
            discovered_before = neighbor in g_score

            if tentative_g_score < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score

                yield (
                    "cost_update",
                    {
                        "position": neighbor,
                        "cost": tentative_g_score,
                        "predecessor": current,
                        "improved": discovered_before,
                    },
                )

                f_score = tentative_g_score + manhattan_distance(neighbor, end)
                counter += 1
                heapq.heappush(open_heap, (f_score, counter, neighbor))
                stats.peak_frontier_size = max(stats.peak_frontier_size, len(open_heap))

                if neighbor != end:
                    yield ("frontier", neighbor)

    stats.runtime_ms = (time.perf_counter() - start_time) * 1000
    stats.found_path = False
