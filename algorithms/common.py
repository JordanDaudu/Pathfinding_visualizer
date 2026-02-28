"""Shared helpers used by multiple pathfinding algorithms."""

from grid import Grid
from models import GridPosition


def reconstruct_path(
    came_from: dict[GridPosition, GridPosition],
    end: GridPosition,
) -> list[GridPosition]:
    """Rebuild a path by walking predecessor links backwards from the goal.

    The returned list excludes the start node and includes the end node. That
    matches how the renderer currently draws the final path on top of the grid.
    """
    path: list[GridPosition] = []
    current = end

    while current in came_from:
        path.append(current)
        current = came_from[current]

    path.reverse()
    return path


def manhattan_distance(a: GridPosition, b: GridPosition) -> int:
    """Return Manhattan distance on a 4-direction grid."""
    return abs(a.row - b.row) + abs(a.col - b.col)


def calculate_path_cost(grid: Grid, path: list[GridPosition]) -> int:
    """Sum the cost of entering every node on a reconstructed path."""
    return sum(grid.get_weight(position) for position in path)
