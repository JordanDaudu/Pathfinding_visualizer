"""Depth-First Search implementation.

DFS dives deep along one branch before backtracking. It is great for exploring
traversal behavior, but it is not a shortest-path algorithm.
"""

import time

from algorithms.base import register_algorithm
from algorithms.common import calculate_path_cost, reconstruct_path
from grid import Grid
from models import GridPosition, SearchStats


@register_algorithm("DFS")
def dfs_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for a DFS run."""
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    stack: list[GridPosition] = [grid.start]
    discovered: set[GridPosition] = {grid.start}
    came_from: dict[GridPosition, GridPosition] = {}

    stats.peak_frontier_size = max(stats.peak_frontier_size, len(stack))

    while stack:
        current = stack.pop()

        if current != grid.start:
            stats.visited_count += 1
            yield ("visit", current)

        if current == grid.end:
            path = reconstruct_path(came_from, grid.end)
            stats.path_steps = len(path)
            stats.path_cost = calculate_path_cost(grid, path)
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = True
            yield ("path", path)
            return

        # Reverse neighbors so the visual traversal order stays stable and
        # intuitive relative to the chosen direction list in Grid.neighbors().
        neighbors = list(grid.neighbors(current))
        neighbors.reverse()

        for neighbor in neighbors:
            if neighbor in discovered:
                continue

            discovered.add(neighbor)
            came_from[neighbor] = current
            stack.append(neighbor)
            stats.peak_frontier_size = max(stats.peak_frontier_size, len(stack))

            if neighbor != grid.end:
                yield ("frontier", neighbor)

    stats.runtime_ms = (time.perf_counter() - start_time) * 1000
    stats.found_path = False
