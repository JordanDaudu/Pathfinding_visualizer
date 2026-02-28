"""IDA* implementation.

IDA* trades lower memory usage for more repeated search work. It performs a
series of depth-first passes with an increasing A*-style cost threshold.
"""

import time

from algorithms.base import register_algorithm
from algorithms.common import manhattan_distance
from grid import Grid
from models import GridPosition, SearchStats

_FOUND = object()


@register_algorithm("IDA*")
def ida_star_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for an IDA* run."""
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    start = grid.start
    end = grid.end

    threshold = manhattan_distance(start, end)
    path: list[GridPosition] = [start]
    # Tracks the best g-cost seen for each node across iterations so the debug
    # overlay can still show meaningful cost improvements.
    best_seen: dict[GridPosition, int] = {start: 0}

    while True:
        result = yield from _search(grid, path, 0, threshold, end, stats, best_seen)

        if result is _FOUND:
            final_path = path[1:]
            stats.path_steps = len(final_path)
            stats.path_cost = _path_cost(grid, path)
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = True
            yield ("path", final_path)
            return

        if result == float("inf"):
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = False
            return

        threshold = int(result)


def _search(
    grid: Grid,
    path: list[GridPosition],
    g_cost: int,
    threshold: int,
    goal: GridPosition,
    stats: SearchStats,
    best_seen: dict[GridPosition, int],
):
    """Recursive depth-first pass used by IDA*.

    Returns either:
    - ``_FOUND`` if the goal was reached
    - the next threshold candidate if the current branch exceeded the threshold
    - ``float('inf')`` if no candidate was found in this branch
    """
    current = path[-1]
    f_score = g_cost + manhattan_distance(current, goal)

    if f_score > threshold:
        return f_score

    if current != path[0]:
        stats.visited_count += 1
        yield ("visit", current)

    if current == goal:
        return _FOUND

    minimum = float("inf")
    stats.peak_frontier_size = max(stats.peak_frontier_size, len(path))

    for neighbor in grid.neighbors(current):
        if neighbor in path:
            continue

        tentative_cost = g_cost + grid.get_weight(neighbor)
        discovered_before = neighbor in best_seen

        if tentative_cost < best_seen.get(neighbor, float("inf")):
            best_seen[neighbor] = tentative_cost
            yield (
                "cost_update",
                {
                    "position": neighbor,
                    "cost": tentative_cost,
                    "predecessor": current,
                    "improved": discovered_before,
                },
            )

        path.append(neighbor)
        if neighbor != goal:
            yield ("frontier", neighbor)

        result = yield from _search(
            grid,
            path,
            tentative_cost,
            threshold,
            goal,
            stats,
            best_seen,
        )

        if result is _FOUND:
            return _FOUND

        if result < minimum:
            minimum = result

        path.pop()

    return minimum


def _path_cost(grid: Grid, path: list[GridPosition]) -> int:
    """Return the total path cost for the final IDA* route."""
    return sum(grid.get_weight(position) for position in path[1:])
