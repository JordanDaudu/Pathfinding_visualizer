"""Breadth-First Search implementation.

BFS ignores tile weights and explores the graph layer by layer. That makes it a
useful baseline algorithm for unweighted grids.
"""

import time
from collections import deque

from algorithms.base import register_algorithm
from algorithms.common import calculate_path_cost, reconstruct_path
from grid import Grid
from models import GridPosition, SearchStats


@register_algorithm("BFS")
def bfs_steps(grid: Grid, stats: SearchStats):
    """Yield visualization steps for a BFS run."""
    if grid.start is None or grid.end is None:
        return

    start_time = time.perf_counter()
    queue: deque[GridPosition] = deque([grid.start])
    visited: set[GridPosition] = {grid.start}
    came_from: dict[GridPosition, GridPosition] = {}

    stats.peak_frontier_size = max(stats.peak_frontier_size, len(queue))

    while queue:
        current = queue.popleft()

        if current != grid.start:
            stats.visited_count += 1
            yield ("visit", current)

        if current == grid.end:
            path = reconstruct_path(came_from, grid.end)
            stats.path_steps = len(path)
            # BFS is unweighted, but showing cost is still useful when the board
            # itself carries weights for comparison with weighted algorithms.
            stats.path_cost = calculate_path_cost(grid, path)
            stats.runtime_ms = (time.perf_counter() - start_time) * 1000
            stats.found_path = True
            yield ("path", path)
            return

        for neighbor in grid.neighbors(current):
            if neighbor in visited:
                continue

            visited.add(neighbor)
            came_from[neighbor] = current
            queue.append(neighbor)
            stats.peak_frontier_size = max(stats.peak_frontier_size, len(queue))

            if neighbor != grid.end:
                yield ("frontier", neighbor)

    stats.runtime_ms = (time.perf_counter() - start_time) * 1000
    stats.found_path = False
