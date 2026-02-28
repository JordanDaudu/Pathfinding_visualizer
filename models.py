"""Shared data models used across the project.

This module contains lightweight enums and dataclasses that define the app's
core vocabulary: what a cell can be, how editing modes are represented, and
what algorithm stats / debug overlay data should store.
"""

from dataclasses import dataclass, field
from enum import Enum, auto


class CellState(Enum):
    """High-level visual state of a grid cell.

    These states are about the *current visualization*, not just permanent map
    data. For example, a cell may temporarily become FRONTIER or VISITED during
    an algorithm run, then return to EMPTY when the search is cleared.
    """

    EMPTY = auto()
    WALL = auto()
    START = auto()
    END = auto()
    FRONTIER = auto()
    VISITED = auto()
    PATH = auto()


class PlacementMode(Enum):
    """Current editing tool selected by the user."""

    WALL = auto()
    START = auto()
    END = auto()
    ERASE = auto()
    WEIGHT = auto()


@dataclass(frozen=True)
class GridPosition:
    """Immutable row / column coordinate inside the logical grid."""

    row: int
    col: int


@dataclass
class SearchStats:
    """Summary of the latest or current algorithm run.

    These values feed the bottom status bar and part of the right-side panel.
    They are deliberately small and user-facing.
    """

    algorithm_name: str = "BFS"
    visited_count: int = 0
    path_steps: int = 0
    path_cost: int = 0
    runtime_ms: float = 0.0
    found_path: bool = False
    peak_frontier_size: int = 0
    negative_cycle_detected: bool = False


@dataclass
class SearchDebugData:
    """Detailed per-node debug data for the optional overlay.

    This structure is intentionally separate from :class:`SearchStats` because
    it is algorithm-internal detail rather than high-level run summary.
    """

    # Best known path cost to each node seen so far.
    best_costs: dict[GridPosition, int | float] = field(default_factory=dict)
    # Current predecessor that defines the best-known route to each node.
    predecessors: dict[GridPosition, GridPosition] = field(default_factory=dict)
    # Number of times a node's best cost was relaxed / improved.
    relax_counts: dict[GridPosition, int] = field(default_factory=dict)
    # Short-lived highlight counter used to flash nodes whose cost improved.
    improved_flash_frames: dict[GridPosition, int] = field(default_factory=dict)
    # Nodes that are considered "finalized" by algorithms such as Dijkstra / A*.
    finalized_nodes: set[GridPosition] = field(default_factory=set)
