"""Grid storage and graph-related helpers.

The UI presents the world as a tile grid, but the pathfinding algorithms treat
that grid as an implicit graph:

- each traversable cell is a node
- each valid neighbor move is an edge
- entering a cell uses that cell's weight as the edge cost

This module owns the permanent board state and exposes helper methods that make
that graph representation easy to consume from the algorithms package.
"""

from collections import deque
from typing import Iterable

from config import MAX_WEIGHT, MIN_WEIGHT
from models import CellState, GridPosition


class Grid:
    """Mutable board model used by both the renderer and algorithms."""

    def __init__(self, rows: int, cols: int) -> None:
        self.rows = rows
        self.cols = cols
        self.cells: list[list[CellState]] = [
            [CellState.EMPTY for _ in range(cols)] for _ in range(rows)
        ]
        # Weight 1 means "default traversal cost".
        self.weights: list[list[int]] = [[1 for _ in range(cols)] for _ in range(rows)]
        self.start: GridPosition | None = None
        self.end: GridPosition | None = None

    def in_bounds(self, position: GridPosition) -> bool:
        """Return ``True`` if a position is inside the logical grid."""
        return 0 <= position.row < self.rows and 0 <= position.col < self.cols

    def get_state(self, position: GridPosition) -> CellState:
        """Read the current visual / logical state of a cell."""
        return self.cells[position.row][position.col]

    def set_state(self, position: GridPosition, state: CellState) -> None:
        """Overwrite the current state of a cell."""
        self.cells[position.row][position.col] = state

    def get_weight(self, position: GridPosition) -> int:
        """Return the current traversal cost associated with a cell."""
        return self.weights[position.row][position.col]

    def set_weight(self, position: GridPosition, weight: int) -> None:
        """Paint a weight on a traversable cell.

        Rules:
        - start / end cells keep the default cost of 1
        - walls cannot carry weights
        - zero is not allowed, so it is remapped to 1
        - values are clamped to the configured min / max range
        """
        if position == self.start or position == self.end:
            return
        if self.get_state(position) == CellState.WALL:
            return

        clamped_weight = max(MIN_WEIGHT, min(MAX_WEIGHT, weight))
        if clamped_weight == 0:
            clamped_weight = 1
        self.weights[position.row][position.col] = clamped_weight

    def has_negative_weights(self) -> bool:
        """Check whether the current board contains any negative traversable cells."""
        for row in range(self.rows):
            for col in range(self.cols):
                position = GridPosition(row, col)
                if self.get_state(position) == CellState.WALL:
                    continue
                if position in (self.start, self.end):
                    continue
                if self.get_weight(position) < 0:
                    return True
        return False

    def clear_search_visuals(self) -> None:
        """Remove temporary search colors while keeping the map itself intact.

        This is what powers the ``C`` shortcut: walls, start/end, and weights are
        preserved, but frontier / visited / path states are erased.
        """
        for row in range(self.rows):
            for col in range(self.cols):
                state = self.cells[row][col]
                if state in (CellState.FRONTIER, CellState.VISITED, CellState.PATH):
                    self.cells[row][col] = CellState.EMPTY

        if self.start is not None:
            self.set_state(self.start, CellState.START)
        if self.end is not None:
            self.set_state(self.end, CellState.END)

    def reset_all(self) -> None:
        """Reset the board back to a blank grid with default weights."""
        self.cells = [[CellState.EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        self.weights = [[1 for _ in range(self.cols)] for _ in range(self.rows)]
        self.start = None
        self.end = None

    def set_start(self, position: GridPosition) -> None:
        """Place or move the start node.

        If the chosen cell was previously the end node, the end marker is removed
        so the two special nodes never overlap.
        """
        if self.start is not None:
            self.set_state(self.start, CellState.EMPTY)

        if self.end == position:
            self.end = None

        self.start = position
        self.weights[position.row][position.col] = 1
        self.set_state(position, CellState.START)

    def set_end(self, position: GridPosition) -> None:
        """Place or move the end node.

        If the chosen cell was previously the start node, the start marker is
        removed so the two special nodes never overlap.
        """
        if self.end is not None:
            self.set_state(self.end, CellState.EMPTY)

        if self.start == position:
            self.start = None

        self.end = position
        self.weights[position.row][position.col] = 1
        self.set_state(position, CellState.END)

    def toggle_wall(self, position: GridPosition) -> None:
        """Toggle a normal cell between EMPTY and WALL.

        Walls cannot replace start or end. When a cell becomes a wall, its weight
        is reset to 1 because the value no longer matters.
        """
        if position == self.start or position == self.end:
            return

        current = self.get_state(position)
        if current == CellState.WALL:
            self.set_state(position, CellState.EMPTY)
        elif current == CellState.EMPTY:
            self.set_state(position, CellState.WALL)
            self.weights[position.row][position.col] = 1

    def erase(self, position: GridPosition) -> None:
        """Fully clear a cell, including start/end markers and custom weight."""
        if position == self.start:
            self.start = None
        if position == self.end:
            self.end = None
        self.weights[position.row][position.col] = 1
        self.set_state(position, CellState.EMPTY)

    def neighbors(self, position: GridPosition) -> Iterable[GridPosition]:
        """Yield 4-direction traversable neighbors for a cell."""
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for row_offset, col_offset in directions:
            neighbor = GridPosition(position.row + row_offset, position.col + col_offset)
            if self.in_bounds(neighbor) and self.get_state(neighbor) != CellState.WALL:
                yield neighbor

    def traversable_positions(self) -> list[GridPosition]:
        """Return every node that currently exists in the implicit graph."""
        positions: list[GridPosition] = []
        for row in range(self.rows):
            for col in range(self.cols):
                position = GridPosition(row, col)
                if self.get_state(position) != CellState.WALL:
                    positions.append(position)
        return positions

    def directed_edges(self) -> list[tuple[GridPosition, GridPosition, int]]:
        """Materialize the grid as a list of directed weighted edges.

        Each edge uses the *target* cell weight as its traversal cost. That means
        moving into a heavy cell is expensive regardless of which direction the
        move came from.
        """
        edges: list[tuple[GridPosition, GridPosition, int]] = []
        for position in self.traversable_positions():
            for neighbor in self.neighbors(position):
                edges.append((position, neighbor, self.get_weight(neighbor)))
        return edges

    def positions_that_can_reach(self, goal: GridPosition) -> set[GridPosition]:
        """Return all traversable nodes that can still reach the given goal.

        Bellman-Ford uses this helper when checking negative cycles. A negative
        cycle only matters if it is reachable from the start *and* can still lead
        to the end node.
        """
        reachable: set[GridPosition] = {goal}
        queue: deque[GridPosition] = deque([goal])

        while queue:
            current = queue.popleft()
            for neighbor in self.neighbors(current):
                if neighbor in reachable:
                    continue
                reachable.add(neighbor)
                queue.append(neighbor)

        return reachable
