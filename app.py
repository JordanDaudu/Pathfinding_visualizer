"""Main application controller.

``PathfindingApp`` ties together four major responsibilities:

- window lifecycle and responsive layout updates
- user input handling
- running algorithm step generators
- passing state to the renderer every frame

The actual pathfinding logic stays inside ``algorithms/``. This class only
coordinates those algorithms and translates their yielded actions into visual
state changes.
"""


import sys
from pathlib import Path
from typing import Generator

import pygame

from algorithm_info import ALGORITHM_INFO
from algorithms import ALGORITHM_REGISTRY
from config import (
    DEFAULT_BRUSH_WEIGHT,
    GRID_COLS,
    GRID_ROWS,
    MAX_WEIGHT,
    MIN_WEIGHT,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    build_initial_window_size,
    build_layout,
)
from grid import Grid
from models import CellState, GridPosition, PlacementMode, SearchDebugData, SearchStats
from renderer import Renderer


class PathfindingApp:
    """Own the runtime state of the application and its event loop."""

    def __init__(self) -> None:
        """Initialize pygame, build the initial layout, and create app state."""
        pygame.init()
        pygame.display.set_caption("Pathfinding Visualizer")
        self.set_window_icon()

        self.display_size = self.get_display_size()
        initial_width, initial_height = build_initial_window_size(*self.display_size)
        self.layout = build_layout(initial_width, initial_height)

        self.is_fullscreen = False
        self.windowed_size = (self.layout.window_width, self.layout.window_height)

        self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()

        # Grid stores the logical board; renderer only draws what it sees.
        self.grid = Grid(GRID_ROWS, GRID_COLS)
        self.renderer = Renderer(self.layout)

        self.available_algorithms = [
            name for name in ALGORITHM_INFO if name in ALGORITHM_REGISTRY
        ]
        if not self.available_algorithms:
            raise RuntimeError("No algorithms were registered.")

        self.algorithm_shortcuts = [
            (str(index + 1), name)
            for index, name in enumerate(self.available_algorithms[:9])
        ]

        self.mode = PlacementMode.WALL
        self.weight_brush = DEFAULT_BRUSH_WEIGHT
        self.debug_overlay_enabled = True

        self.stats = SearchStats(algorithm_name=self.available_algorithms[0])
        self.debug_data = SearchDebugData()

        # Algorithms run as generators so the app can animate them step-by-step.
        self.algorithm_generator: Generator | None = None
        self.is_running_algorithm = False
        self.steps_per_frame = 3
        self.fps = 60

    def set_window_icon(self) -> None:
        """Load and apply the custom window icon if the file exists."""
        icon_path = Path(__file__).resolve().parent / "assets" / "app_icon.png"

        if not icon_path.exists():
            return

        try:
            icon_surface = pygame.image.load(str(icon_path))
            pygame.display.set_icon(icon_surface)
        except pygame.error:
            # Fail silently so the app still runs even if the icon cannot be loaded.
            pass

    def get_display_size(self) -> tuple[int, int]:
        """Return the current desktop size used for safe window sizing."""
        desktop_sizes = pygame.display.get_desktop_sizes()
        if desktop_sizes:
            return desktop_sizes[0]

        info = pygame.display.Info()
        return info.current_w, info.current_h

    def rebuild_layout(self, width: int, height: int) -> None:
        """Recompute layout measurements and rebuild the renderer."""
        self.layout = build_layout(width, height)
        self.renderer = Renderer(self.layout)

    def apply_window_size(self, width: int, height: int) -> None:
        """Apply a new window size while respecting the configured minimums."""
        width = max(MIN_WINDOW_WIDTH, width)
        height = max(MIN_WINDOW_HEIGHT, height)

        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        self.rebuild_layout(width, height)
        self.windowed_size = (width, height)

    def toggle_fullscreen(self) -> None:
        """Toggle between resizable windowed mode and fullscreen mode."""
        if not self.is_fullscreen:
            self.windowed_size = self.screen.get_size()
            self.display_size = self.get_display_size()
            self.screen = pygame.display.set_mode(self.display_size, pygame.FULLSCREEN)
            self.rebuild_layout(*self.display_size)
            self.is_fullscreen = True
        else:
            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
            self.rebuild_layout(*self.windowed_size)
            self.is_fullscreen = False

    def run(self) -> None:
        """Run the main frame loop until the window is closed."""
        while True:
            self.handle_events()
            self.update_algorithm()
            self.tick_debug_overlays()
            self.renderer.draw(
                self.screen,
                self.grid,
                self.mode,
                self.stats,
                self.debug_data,
                self.debug_overlay_enabled,
                self.steps_per_frame,
                self.weight_brush,
                self.algorithm_shortcuts,
            )
            self.clock.tick(self.fps)

    def handle_events(self) -> None:
        """Dispatch pygame events to the appropriate input handlers."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.VIDEORESIZE and not self.is_fullscreen:
                self.apply_window_size(event.w, event.h)

            if event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_left_click()
                elif event.button == 3:
                    self.handle_right_click()

            if event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
                if self.mode in (
                    PlacementMode.WALL,
                    PlacementMode.ERASE,
                    PlacementMode.WEIGHT,
                ):
                    self.handle_left_click()

    def handle_keydown(self, key: int) -> None:
        """Handle all keyboard shortcuts supported by the visualizer."""
        if key == pygame.K_F11:
            self.toggle_fullscreen()
            return

        if key == pygame.K_TAB:
            self.debug_overlay_enabled = not self.debug_overlay_enabled
            return

        if pygame.K_1 <= key <= pygame.K_9:
            index = key - pygame.K_1
            if index < len(self.available_algorithms):
                self.cancel_algorithm()
                self.grid.clear_search_visuals()
                self.stats.algorithm_name = self.available_algorithms[index]
                self.reset_stats(keep_algorithm=True)
            return

        if key == pygame.K_s:
            self.mode = PlacementMode.START
        elif key == pygame.K_e:
            self.mode = PlacementMode.END
        elif key == pygame.K_w:
            self.mode = PlacementMode.WALL
        elif key == pygame.K_t:
            self.mode = PlacementMode.WEIGHT
        elif key == pygame.K_d:
            self.mode = PlacementMode.ERASE
        elif key == pygame.K_c:
            self.cancel_algorithm()
            self.grid.clear_search_visuals()
            self.reset_stats(keep_algorithm=True)
        elif key == pygame.K_r:
            self.cancel_algorithm()
            self.grid.reset_all()
            self.reset_stats(keep_algorithm=True)
        elif key == pygame.K_SPACE:
            self.start_selected_algorithm()
        elif key == pygame.K_UP:
            self.steps_per_frame = min(60, self.steps_per_frame + 1)
        elif key == pygame.K_DOWN:
            self.steps_per_frame = max(1, self.steps_per_frame - 1)
        elif key == pygame.K_LEFTBRACKET:
            self.weight_brush = self.adjust_weight_brush(-1)
        elif key == pygame.K_RIGHTBRACKET:
            self.weight_brush = self.adjust_weight_brush(1)

    def adjust_weight_brush(self, delta: int) -> int:
        """Move the weight brush up or down while skipping zero.

        Weight 1 is the default traversal cost, so stepping from positive to
        negative (or back) jumps directly between 1 and -1.
        """
        new_weight = self.weight_brush + delta

        if delta < 0 and self.weight_brush == 1:
            new_weight = -1
        elif delta > 0 and self.weight_brush == -1:
            new_weight = 1

        new_weight = max(MIN_WEIGHT, min(MAX_WEIGHT, new_weight))
        if new_weight == 0:
            new_weight = 1 if delta > 0 else -1
        return new_weight

    def handle_left_click(self) -> None:
        """Apply the active editing tool to the cell under the cursor."""
        if self.is_running_algorithm:
            return

        position = self.mouse_to_grid_position(pygame.mouse.get_pos())
        if position is None:
            return

        self.grid.clear_search_visuals()
        self.reset_stats(keep_algorithm=True)

        if self.mode == PlacementMode.START:
            self.grid.set_start(position)
        elif self.mode == PlacementMode.END:
            self.grid.set_end(position)
        elif self.mode == PlacementMode.WALL:
            self.grid.toggle_wall(position)
        elif self.mode == PlacementMode.WEIGHT:
            self.grid.set_weight(position, self.weight_brush)
        elif self.mode == PlacementMode.ERASE:
            self.grid.erase(position)

    def handle_right_click(self) -> None:
        """Right-click always performs a full erase on the hovered cell."""
        if self.is_running_algorithm:
            return

        position = self.mouse_to_grid_position(pygame.mouse.get_pos())
        if position is None:
            return

        self.grid.clear_search_visuals()
        self.reset_stats(keep_algorithm=True)
        self.grid.erase(position)

    def mouse_to_grid_position(self, mouse_pos: tuple[int, int]) -> GridPosition | None:
        """Convert a screen-space mouse coordinate into a grid coordinate."""
        mouse_x, mouse_y = mouse_pos

        inside_x = (
            self.layout.grid_offset_x
            <= mouse_x
            < self.layout.grid_offset_x + self.layout.grid_width
        )
        inside_y = (
            self.layout.grid_offset_y
            <= mouse_y
            < self.layout.grid_offset_y + self.layout.grid_height
        )
        if not (inside_x and inside_y):
            return None

        col = (mouse_x - self.layout.grid_offset_x) // self.layout.cell_size
        row = (mouse_y - self.layout.grid_offset_y) // self.layout.cell_size
        return GridPosition(row, col)

    def start_selected_algorithm(self) -> None:
        """Start the currently selected algorithm if start and end exist."""
        if self.grid.start is None or self.grid.end is None:
            return

        self.cancel_algorithm()
        self.grid.clear_search_visuals()
        self.reset_stats(keep_algorithm=True)

        algorithm_definition = ALGORITHM_REGISTRY.get(self.stats.algorithm_name)
        if algorithm_definition is None:
            return

        self.algorithm_generator = algorithm_definition.runner(self.grid, self.stats)
        self.is_running_algorithm = self.algorithm_generator is not None

    def cancel_algorithm(self) -> None:
        """Stop the current algorithm generator immediately."""
        self.algorithm_generator = None
        self.is_running_algorithm = False

    def update_algorithm(self) -> None:
        """Advance the active algorithm by a small number of yielded steps."""
        if not self.is_running_algorithm or self.algorithm_generator is None:
            return

        try:
            for _ in range(self.steps_per_frame):
                action, payload = next(self.algorithm_generator)
                self.apply_algorithm_step(action, payload)
        except StopIteration:
            self.cancel_algorithm()

    def apply_algorithm_step(
        self,
        action: str,
        payload: GridPosition | list[GridPosition] | dict | None,
    ) -> None:
        """Apply a single yielded action from an algorithm generator.

        The action protocol is the bridge between algorithm logic and the visual
        layer. Algorithms never draw directly; they only emit structured events
        such as ``visit``, ``frontier``, ``cost_update``, and ``path``.
        """
        if action == "frontier" and isinstance(payload, GridPosition):
            current_state = self.grid.get_state(payload)
            if current_state == CellState.EMPTY:
                self.grid.set_state(payload, CellState.FRONTIER)

        elif action == "visit" and isinstance(payload, GridPosition):
            current_state = self.grid.get_state(payload)
            if current_state in (CellState.EMPTY, CellState.FRONTIER):
                self.grid.set_state(payload, CellState.VISITED)

        elif action == "path" and isinstance(payload, list):
            for position in payload:
                if position not in (self.grid.start, self.grid.end):
                    self.grid.set_state(position, CellState.PATH)

        elif action == "finalize" and isinstance(payload, GridPosition):
            self.debug_data.finalized_nodes.add(payload)

        elif action == "cost_update" and isinstance(payload, dict):
            position = payload.get("position")
            predecessor = payload.get("predecessor")
            cost = payload.get("cost")
            improved = payload.get("improved", False)

            if not isinstance(position, GridPosition):
                return
            if predecessor is not None and not isinstance(predecessor, GridPosition):
                return
            if not isinstance(cost, (int, float)):
                return

            if isinstance(cost, float) and cost.is_integer():
                stored_cost = int(cost)
            else:
                stored_cost = cost

            self.debug_data.best_costs[position] = stored_cost

            if predecessor is not None:
                self.debug_data.predecessors[position] = predecessor

            self.debug_data.relax_counts[position] = (
                self.debug_data.relax_counts.get(position, 0) + 1
            )

            if improved:
                self.debug_data.improved_flash_frames[position] = 12

    def tick_debug_overlays(self) -> None:
        """Age temporary overlay highlights such as the improvement flash."""
        expired: list[GridPosition] = []
        for position, frames in self.debug_data.improved_flash_frames.items():
            remaining = frames - 1
            if remaining <= 0:
                expired.append(position)
            else:
                self.debug_data.improved_flash_frames[position] = remaining

        for position in expired:
            self.debug_data.improved_flash_frames.pop(position, None)

    def reset_stats(self, keep_algorithm: bool) -> None:
        """Reset all run-time statistics and overlay data for a fresh search."""
        algorithm_name = (
            self.stats.algorithm_name if keep_algorithm else self.available_algorithms[0]
        )
        self.stats = SearchStats(algorithm_name=algorithm_name)
        self.debug_data = SearchDebugData()