"""Rendering layer for the pathfinding visualizer.

The renderer receives already-computed state from :mod:`app` and turns it into
pygame draw calls. It does not mutate the simulation; its job is purely visual.
"""

import pygame

from algorithm_info import ALGORITHM_INFO
from config import Layout
from grid import Grid
from models import CellState, GridPosition, PlacementMode, SearchDebugData, SearchStats


class Renderer:
    """Draw the current app state to the pygame window each frame."""

    def __init__(self, layout: Layout) -> None:
        """Create fonts and palette values for the current layout size."""
        self.layout = layout

        compact = layout.window_height < 900 or layout.window_width < 1300

        title_size = 20 if compact else 22
        text_size = 16 if compact else 18
        small_size = 14 if compact else 15
        cell_weight_size = 12 if compact else 14
        corner_size = 10 if compact else 11

        self.title_font = pygame.font.SysFont("consolas", title_size)
        self.text_font = pygame.font.SysFont("consolas", text_size)
        self.small_font = pygame.font.SysFont("consolas", small_size)
        self.cell_weight_font = pygame.font.SysFont(
            "consolas", cell_weight_size, bold=True
        )
        self.corner_font = pygame.font.SysFont("consolas", corner_size, bold=True)

        self.colors = {
            "background": (18, 18, 24),
            "panel": (28, 29, 38),
            "panel_dark": (24, 25, 33),
            "grid_border": (80, 82, 96),
            "empty": (38, 41, 53),
            "wall": (25, 25, 25),
            "start": (67, 160, 71),
            "end": (211, 70, 70),
            "frontier": (90, 148, 255),
            "visited": (98, 196, 255),
            "path": (255, 217, 61),
            "text": (232, 234, 239),
            "subtext": (180, 184, 192),
            "accent": (167, 139, 250),
            "warning": (255, 170, 64),
            "danger": (255, 110, 110),
            "panel_outline": (58, 60, 74),
            "weight_text": (245, 245, 245),
            "cost_text_dark": (25, 25, 25),
            "arrow": (220, 220, 235),
            "improved": (178, 94, 255),
            "finalized": (120, 240, 255),
            "relax_count": (255, 240, 170),
        }

    def draw(
        self,
        screen: pygame.Surface,
        grid: Grid,
        mode: PlacementMode,
        stats: SearchStats,
        debug_data: SearchDebugData,
        debug_overlay_enabled: bool,
        steps_per_frame: int,
        weight_brush: int,
        algorithm_shortcuts: list[tuple[str, str]],
    ) -> None:
        """Render the complete frame in a fixed top-to-bottom order."""
        screen.fill(self.colors["background"])
        self.draw_top_panel(
            screen,
            grid,
            mode,
            stats,
            debug_overlay_enabled,
            weight_brush,
            algorithm_shortcuts,
        )
        self.draw_grid(screen, grid, stats, debug_data, debug_overlay_enabled)
        self.draw_side_panel(screen, grid, stats, debug_overlay_enabled)
        self.draw_bottom_panel(screen, stats, steps_per_frame)
        pygame.display.flip()

    def draw_top_panel(
        self,
        screen: pygame.Surface,
        grid: Grid,
        mode: PlacementMode,
        stats: SearchStats,
        debug_overlay_enabled: bool,
        weight_brush: int,
        algorithm_shortcuts: list[tuple[str, str]],
    ) -> None:
        """Draw the title and keyboard shortcut help at the top."""
        panel_rect = pygame.Rect(0, 0, self.layout.window_width, self.layout.top_panel_height)
        pygame.draw.rect(screen, self.colors["panel"], panel_rect)

        title_surface = self.title_font.render(
            "Pathfinding Visualizer",
            True,
            self.colors["text"],
        )
        screen.blit(title_surface, (20, 12))

        algorithms_line = " | ".join(f"{key} {name}" for key, name in algorithm_shortcuts)
        controls_line_one = "S Start | E End | W Wall | T Weight | D Erase"
        controls_line_two = "Space Run | C Clear Search | R Reset All | Up/Down Speed"
        controls_line_three = "[/] Brush Weight | 1 = default cost | Tab Debug Overlay"
        controls_line_four = "F11 Fullscreen | Drag edges to resize"

        lines = [
            algorithms_line,
            controls_line_one,
            controls_line_two,
            controls_line_three,
            controls_line_four,
        ]
        line_y_start = 38
        line_gap = 20 if self.layout.window_height < 900 else 22

        for index, line in enumerate(lines):
            line_surface = self.text_font.render(line, True, self.colors["subtext"])
            screen.blit(line_surface, (20, line_y_start + index * line_gap))

        self.draw_top_right_status(
            screen,
            grid,
            mode,
            stats,
            debug_overlay_enabled,
            weight_brush,
        )

    def draw_top_right_status(
        self,
        screen: pygame.Surface,
        grid: Grid,
        mode: PlacementMode,
        stats: SearchStats,
        debug_overlay_enabled: bool,
        weight_brush: int,
    ) -> None:
        """Draw the compact status box in the top-right corner."""
        box_width = 255
        box_height = 132
        box_x = self.layout.window_width - box_width - 18
        box_y = 12

        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        pygame.draw.rect(screen, self.colors["panel_dark"], box_rect, border_radius=8)
        pygame.draw.rect(
            screen,
            self.colors["panel_outline"],
            box_rect,
            width=1,
            border_radius=8,
        )

        brush_text = (
            f"Weight Brush: {weight_brush} (default)"
            if weight_brush == 1
            else f"Weight Brush: {weight_brush}"
        )

        lines = [
            (f"Mode: {mode.name}", self.colors["accent"]),
            (f"Algorithm: {stats.algorithm_name}", self.colors["accent"]),
            (brush_text, self.colors["accent"]),
            (
                f"Debug Overlay: {'On' if debug_overlay_enabled else 'Off'}",
                self.colors["subtext"],
            ),
            (
                f"Negative Weights: {'Yes' if grid.has_negative_weights() else 'No'}",
                self.colors["danger"] if grid.has_negative_weights() else self.colors["subtext"],
            ),
        ]

        current_y = box_y + 10
        for text, color in lines:
            text_surface = self.small_font.render(text, True, color)
            x = box_x + box_width - 12 - text_surface.get_width()
            screen.blit(text_surface, (x, current_y))
            current_y += 22

    def draw_bottom_panel(
        self,
        screen: pygame.Surface,
        stats: SearchStats,
        steps_per_frame: int,
    ) -> None:
        """Draw the run statistics strip at the bottom of the window."""
        panel_rect = pygame.Rect(
            0,
            self.layout.window_height - self.layout.bottom_panel_height,
            self.layout.window_width,
            self.layout.bottom_panel_height,
        )
        pygame.draw.rect(screen, self.colors["panel"], panel_rect)

        line_one = (
            f"Visited: {stats.visited_count}   |   "
            f"Path Steps: {stats.path_steps}   |   "
            f"Path Cost: {stats.path_cost}   |   "
            f"Time: {stats.runtime_ms:.2f} ms"
        )
        line_two = (
            f"Peak Frontier: {stats.peak_frontier_size}   |   "
            f"Speed: {steps_per_frame}"
        )

        if stats.negative_cycle_detected:
            found_text = "Negative cycle detected on a route that can still reach the goal."
            found_color = self.colors["danger"]
        elif stats.found_path:
            found_text = "Path Found"
            found_color = self.colors["subtext"]
        else:
            found_text = "Path Not Found / Not Run"
            found_color = self.colors["subtext"]

        line_one_surface = self.text_font.render(line_one, True, self.colors["accent"])
        line_two_surface = self.text_font.render(line_two, True, self.colors["accent"])
        found_surface = self.small_font.render(found_text, True, found_color)

        y_base = self.layout.window_height - self.layout.bottom_panel_height + 10
        screen.blit(line_one_surface, (20, y_base))
        screen.blit(line_two_surface, (20 + line_one_surface.get_width() + 28, y_base))
        screen.blit(found_surface, (20, y_base + 28))

    def draw_grid(
        self,
        screen: pygame.Surface,
        grid: Grid,
        stats: SearchStats,
        debug_data: SearchDebugData,
        debug_overlay_enabled: bool,
    ) -> None:
        """Draw the board itself, including optional debug overlays."""
        grid_background_rect = pygame.Rect(
            self.layout.grid_offset_x,
            self.layout.grid_offset_y,
            self.layout.grid_width,
            self.layout.grid_height,
        )
        pygame.draw.rect(screen, self.colors["panel"], grid_background_rect)

        for row in range(grid.rows):
            for col in range(grid.cols):
                position = GridPosition(row, col)
                cell_state = grid.get_state(position)
                color = self.get_cell_color(cell_state, grid.get_weight(position))

                rect = pygame.Rect(
                    self.layout.grid_offset_x + col * self.layout.cell_size,
                    self.layout.grid_offset_y + row * self.layout.cell_size,
                    self.layout.cell_size,
                    self.layout.cell_size,
                )

                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, self.colors["grid_border"], rect, width=1)

                if debug_overlay_enabled:
                    self.draw_predecessor_arrow(screen, rect, position, debug_data)
                    self.draw_debug_outlines(screen, rect, position, debug_data)

                self.draw_cell_center_value(
                    screen,
                    grid,
                    rect,
                    position,
                    cell_state,
                    debug_data,
                    debug_overlay_enabled,
                )

                if debug_overlay_enabled:
                    self.draw_relax_count(screen, rect, position, stats, debug_data)

    def draw_predecessor_arrow(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        position: GridPosition,
        debug_data: SearchDebugData,
    ) -> None:
        """Draw the current predecessor arrow for a node if available."""
        predecessor = debug_data.predecessors.get(position)
        if predecessor is None:
            return

        dx = predecessor.col - position.col
        dy = predecessor.row - position.row
        if abs(dx) + abs(dy) != 1:
            return

        center_x, center_y = rect.center
        arrow_len = max(4, self.layout.cell_size // 3)

        end_x = center_x + dx * arrow_len
        end_y = center_y + dy * arrow_len

        pygame.draw.line(screen, self.colors["arrow"], (center_x, center_y), (end_x, end_y), 1)

        if dx != 0:
            head1 = (end_x - dx * 3, end_y - 3)
            head2 = (end_x - dx * 3, end_y + 3)
        else:
            head1 = (end_x - 3, end_y - dy * 3)
            head2 = (end_x + 3, end_y - dy * 3)

        pygame.draw.line(screen, self.colors["arrow"], (end_x, end_y), head1, 1)
        pygame.draw.line(screen, self.colors["arrow"], (end_x, end_y), head2, 1)

    def draw_debug_outlines(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        position: GridPosition,
        debug_data: SearchDebugData,
    ) -> None:
        """Draw colored outlines for improved / finalized weighted nodes."""
        if position in debug_data.improved_flash_frames:
            pygame.draw.rect(screen, self.colors["improved"], rect, width=2)
        elif position in debug_data.finalized_nodes:
            pygame.draw.rect(screen, self.colors["finalized"], rect, width=2)

    def draw_cell_center_value(
        self,
        screen: pygame.Surface,
        grid: Grid,
        rect: pygame.Rect,
        position: GridPosition,
        state: CellState,
        debug_data: SearchDebugData,
        debug_overlay_enabled: bool,
    ) -> None:
        """Draw either the best-known cost or the painted weight in a cell."""
        if state in (CellState.WALL, CellState.START, CellState.END):
            return

        # In debug mode, a best-known algorithm cost takes priority over the
        # static painted weight because it is more informative during the run.
        if debug_overlay_enabled and position in debug_data.best_costs:
            value = debug_data.best_costs[position]
            if isinstance(value, float) and value.is_integer():
                text = str(int(value))
            else:
                text = str(value)

            text_color = (
                self.colors["cost_text_dark"] if state == CellState.PATH else self.colors["weight_text"]
            )
            value_surface = self.cell_weight_font.render(text, True, text_color)
            value_rect = value_surface.get_rect(center=rect.center)
            screen.blit(value_surface, value_rect)
            return

        weight = grid.get_weight(position)
        if weight == 1:
            return

        weight_surface = self.cell_weight_font.render(
            str(weight),
            True,
            self.colors["weight_text"],
        )
        text_rect = weight_surface.get_rect(center=rect.center)
        screen.blit(weight_surface, text_rect)

    def draw_relax_count(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        position: GridPosition,
        stats: SearchStats,
        debug_data: SearchDebugData,
    ) -> None:
        """Draw how many times a node has been relaxed in the top-right corner."""
        count = debug_data.relax_counts.get(position, 0)
        if count <= 0:
            return

        # Bellman-Ford benefits from seeing every relaxation. Other weighted
        # algorithms would be too noisy, so counts only appear after repeats.
        show_count = stats.algorithm_name == "Bellman-Ford" or count > 1
        if not show_count:
            return

        count_surface = self.corner_font.render(str(count), True, self.colors["relax_count"])
        count_x = rect.right - count_surface.get_width() - 2
        count_y = rect.top + 1
        screen.blit(count_surface, (count_x, count_y))

    def draw_side_panel(
        self,
        screen: pygame.Surface,
        grid: Grid,
        stats: SearchStats,
        debug_overlay_enabled: bool,
    ) -> None:
        """Draw the theory / explanation panel on the right side."""
        panel_rect = pygame.Rect(
            self.layout.side_panel_x,
            self.layout.side_panel_y,
            self.layout.side_panel_width,
            self.layout.side_panel_height,
        )
        pygame.draw.rect(screen, self.colors["panel"], panel_rect, border_radius=8)
        pygame.draw.rect(
            screen,
            self.colors["panel_outline"],
            panel_rect,
            width=1,
            border_radius=8,
        )

        algorithm_data = ALGORITHM_INFO.get(stats.algorithm_name, {})
        display_name = algorithm_data.get("display_name", stats.algorithm_name)
        time_complexity = algorithm_data.get("time_complexity", "Unknown")
        space_complexity = algorithm_data.get("space_complexity", "Unknown")
        optimal = algorithm_data.get("optimal", "Unknown")
        uses_weights = algorithm_data.get("uses_weights", "Unknown")
        description = algorithm_data.get("description", "No description available.")
        grid_note = algorithm_data.get("grid_note", "")
        supports_negative_weights = algorithm_data.get("supports_negative_weights", False)
        negative_weight_warning = algorithm_data.get("negative_weight_warning", "")

        content_x = self.layout.side_panel_x + 14
        content_width = self.layout.side_panel_width - 28
        panel_bottom = self.layout.side_panel_y + self.layout.side_panel_height - 12

        legend_height = 164 if debug_overlay_enabled else 118
        legend_y = panel_bottom - legend_height
        current_y = self.layout.side_panel_y + 14

        current_y = self.draw_wrapped_text(
            screen,
            "Algorithm Theory",
            content_x,
            current_y,
            content_width,
            self.title_font,
            self.colors["text"],
        )
        current_y += 8

        info_lines = [
            f"Selected: {display_name}",
            f"Time: {time_complexity}",
            f"Space: {space_complexity}",
            f"Optimal: {optimal}",
            f"Uses Weights: {uses_weights}",
            f"Negative Weights Present: {'Yes' if grid.has_negative_weights() else 'No'}",
            f"Debug Overlay: {'On' if debug_overlay_enabled else 'Off'}",
        ]
        for line in info_lines:
            current_y = self.draw_wrapped_text(
                screen,
                line,
                content_x,
                current_y,
                content_width,
                self.text_font,
                self.colors["accent"],
            )
            current_y += 2

        if grid.has_negative_weights() and not supports_negative_weights and negative_weight_warning:
            current_y += 8
            current_y = self.draw_wrapped_text(
                screen,
                "Warning",
                content_x,
                current_y,
                content_width,
                self.text_font,
                self.colors["warning"],
            )
            current_y += 4
            current_y = self.draw_wrapped_text(
                screen,
                negative_weight_warning,
                content_x,
                current_y,
                content_width,
                self.small_font,
                self.colors["warning"],
            )

        if stats.negative_cycle_detected:
            current_y += 8
            current_y = self.draw_wrapped_text(
                screen,
                "Bellman-Ford Result",
                content_x,
                current_y,
                content_width,
                self.text_font,
                self.colors["danger"],
            )
            current_y += 4
            current_y = self.draw_wrapped_text(
                screen,
                "A reachable negative cycle can still reach the goal, so no finite shortest path exists.",
                content_x,
                current_y,
                content_width,
                self.small_font,
                self.colors["danger"],
            )

        current_y += 10
        current_y = self.draw_wrapped_text(
            screen,
            "Description",
            content_x,
            current_y,
            content_width,
            self.text_font,
            self.colors["text"],
        )
        current_y += 4
        current_y = self.draw_wrapped_text(
            screen,
            description,
            content_x,
            current_y,
            content_width,
            self.small_font,
            self.colors["subtext"],
        )

        current_y += 10
        current_y = self.draw_wrapped_text(
            screen,
            "Graph Note",
            content_x,
            current_y,
            content_width,
            self.text_font,
            self.colors["text"],
        )
        current_y += 4
        current_y = self.draw_wrapped_text(
            screen,
            grid_note,
            content_x,
            current_y,
            content_width,
            self.small_font,
            self.colors["subtext"],
        )

        current_y += 10
        current_y = self.draw_wrapped_text(
            screen,
            "Observed Run Stats",
            content_x,
            current_y,
            content_width,
            self.text_font,
            self.colors["text"],
        )
        current_y += 4

        observed_lines = [
            f"Visited Nodes: {stats.visited_count}",
            f"Path Steps: {stats.path_steps}",
            f"Path Cost: {stats.path_cost}",
            f"Runtime: {stats.runtime_ms:.2f} ms",
            f"Peak Frontier Size: {stats.peak_frontier_size}",
            f"Found Path: {'Yes' if stats.found_path else 'No'}",
        ]
        for line in observed_lines:
            current_y = self.draw_wrapped_text(
                screen,
                line,
                content_x,
                current_y,
                content_width,
                self.small_font,
                self.colors["subtext"],
            )
            current_y += 1

        if current_y + 8 < legend_y:
            self.draw_legend_box(
                screen=screen,
                x=content_x,
                y=legend_y,
                width=content_width,
                height=legend_height,
                debug_overlay_enabled=debug_overlay_enabled,
            )

    def draw_legend_box(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        width: int,
        height: int,
        debug_overlay_enabled: bool,
    ) -> None:
        """Draw the legend describing colors and overlay states."""
        legend_rect = pygame.Rect(x, y, width, height)

        pygame.draw.rect(screen, self.colors["panel_dark"], legend_rect, border_radius=8)
        pygame.draw.rect(
            screen,
            self.colors["panel_outline"],
            legend_rect,
            width=1,
            border_radius=8,
        )

        title_surface = self.text_font.render("Legend", True, self.colors["text"])
        screen.blit(title_surface, (x + 10, y + 8))

        if debug_overlay_enabled:
            items = [
                ("Wall", self.colors["wall"]),
                ("Frontier", self.colors["frontier"]),
                ("Visited", self.colors["visited"]),
                ("Path", self.colors["path"]),
                ("Improved", self.colors["improved"]),
                ("Finalized", self.colors["finalized"]),
                ("Positive Weight", self.get_cell_color(CellState.EMPTY, 5)),
                ("Negative Weight", self.get_cell_color(CellState.EMPTY, -5)),
                ("Start", self.colors["start"]),
                ("End", self.colors["end"]),
            ]
            left_count = 5
        else:
            items = [
                ("Wall", self.colors["wall"]),
                ("Frontier", self.colors["frontier"]),
                ("Visited", self.colors["visited"]),
                ("Path", self.colors["path"]),
                ("Positive Weight", self.get_cell_color(CellState.EMPTY, 5)),
                ("Negative Weight", self.get_cell_color(CellState.EMPTY, -5)),
                ("Start", self.colors["start"]),
                ("End", self.colors["end"]),
            ]
            left_count = 4

        left_x = x + 12
        right_x = x + width // 2 + 8
        start_y = y + 34
        row_gap = 21

        for index, (label, color) in enumerate(items[:left_count]):
            self.draw_legend_item(screen, left_x, start_y + index * row_gap, label, color)

        for index, (label, color) in enumerate(items[left_count:]):
            self.draw_legend_item(screen, right_x, start_y + index * row_gap, label, color)

    def draw_legend_item(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        label: str,
        color: tuple[int, int, int],
    ) -> None:
        """Draw one legend swatch plus its label."""
        swatch_rect = pygame.Rect(x, y + 2, 14, 14)
        pygame.draw.rect(screen, color, swatch_rect)
        pygame.draw.rect(screen, self.colors["grid_border"], swatch_rect, width=1)

        label_surface = self.small_font.render(label, True, self.colors["subtext"])
        screen.blit(label_surface, (x + 22, y))

    def draw_wrapped_text(
        self,
        screen: pygame.Surface,
        text: str,
        x: int,
        y: int,
        max_width: int,
        font: pygame.font.Font,
        color: tuple[int, int, int],
    ) -> int:
        """Render wrapped text within a constrained maximum width."""
        words = text.split()
        if not words:
            return y

        line = ""
        line_height = font.get_linesize()

        for word in words:
            test_line = word if not line else f"{line} {word}"
            if font.size(test_line)[0] <= max_width:
                line = test_line
            else:
                line_surface = font.render(line, True, color)
                screen.blit(line_surface, (x, y))
                y += line_height
                line = word

        if line:
            line_surface = font.render(line, True, color)
            screen.blit(line_surface, (x, y))
            y += line_height

        return y

    def get_cell_color(self, state: CellState, weight: int) -> tuple[int, int, int]:
        """Choose the base fill color for a cell from its state and weight."""
        if state == CellState.EMPTY:
            if weight < 0:
                intensity = min(170, 70 + abs(weight) * 11)
                return (intensity, 58, 62)

            if weight > 1:
                intensity = min(170, 70 + weight * 10)
                return (50, 80, intensity)

            return self.colors["empty"]

        if state == CellState.WALL:
            return self.colors["wall"]
        if state == CellState.START:
            return self.colors["start"]
        if state == CellState.END:
            return self.colors["end"]
        if state == CellState.FRONTIER:
            return self.colors["frontier"]
        if state == CellState.VISITED:
            return self.colors["visited"]
        if state == CellState.PATH:
            return self.colors["path"]

        return self.colors["empty"]
