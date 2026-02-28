"""Bellman-Ford implementation with negative-cycle detection.

Bellman-Ford repeatedly relaxes every edge, making it slower than Dijkstra on
non-negative grids, but much more expressive for teaching negative weights.
"""

import time

from algorithms.base import register_algorithm
from algorithms.common import reconstruct_path
from grid import Grid
from models import GridPosition, SearchStats


@register_algorithm("Bellman-Ford")
def bellman_ford_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for a Bellman-Ford run."""
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    start = grid.start
    end = grid.end

    vertices = grid.traversable_positions()
    edges = grid.directed_edges()

    distance: dict[GridPosition, float] = {
        vertex: float("inf") for vertex in vertices
    }
    came_from: dict[GridPosition, GridPosition] = {}
    discovered: set[GridPosition] = {start}
    # Tracks which nodes already contributed to "visited_count" so the stat is
    # not inflated by repeated relaxations.
    relaxed_once: set[GridPosition] = set()

    distance[start] = 0.0
    # There is no real frontier heap here, but edge count is a useful upper
    # bound for explaining how much work the algorithm may need to track.
    stats.peak_frontier_size = len(edges)

    for _ in range(max(0, len(vertices) - 1)):
        changed = False

        for source, target, weight in edges:
            if distance[source] == float("inf"):
                continue

            candidate = distance[source] + weight
            discovered_before = distance[target] != float("inf")

            if candidate < distance[target]:
                distance[target] = candidate
                came_from[target] = source
                changed = True

                yield (
                    "cost_update",
                    {
                        "position": target,
                        "cost": candidate,
                        "predecessor": source,
                        "improved": discovered_before,
                    },
                )

                if target not in discovered:
                    discovered.add(target)
                    if target != end:
                        yield ("frontier", target)

                if target != start and target not in relaxed_once:
                    relaxed_once.add(target)
                    stats.visited_count += 1

                if target != end:
                    yield ("visit", target)

        # Early exit if a full pass makes no improvement.
        if not changed:
            break

    can_reach_end = grid.positions_that_can_reach(end)
    for source, target, weight in edges:
        if distance[source] == float("inf"):
            continue
        if distance[source] + weight < distance[target] and target in can_reach_end:
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.negative_cycle_detected = True
            stats.found_path = False
            stats.path_steps = 0
            stats.path_cost = 0
            return

    if distance[end] != float("inf"):
        path = reconstruct_path(came_from, end)
        stats.path_steps = len(path)
        stats.path_cost = int(distance[end])
        stats.runtime_ms = (time.perf_counter() - start_time) * 1000
        stats.found_path = True
        yield ("path", path)
        return

    stats.runtime_ms = (time.perf_counter() - start_time) * 1000
    stats.found_path = False
