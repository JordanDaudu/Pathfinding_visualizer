"""Central configuration and responsive layout calculations.

This module keeps two kinds of data in one place:

1. Project-wide constants such as grid size, default brush values, and minimum
   window dimensions.
2. A small layout builder that converts the current window size into concrete UI
   measurements used by the renderer.

Keeping layout math here prevents the renderer and app controller from being
filled with repeated "magic numbers".
"""

from dataclasses import dataclass

# Preferred startup window size. The app will try to use this size first,
# but it may shrink on smaller monitors.
PREFERRED_WINDOW_WIDTH = 1380
PREFERRED_WINDOW_HEIGHT = 1080

# Extra safety margins used when choosing the first window size. These margins
# help avoid opening the window partially off-screen on Windows.
INITIAL_WINDOW_MARGIN_X = 180
INITIAL_WINDOW_MARGIN_Y = 220

# Hard minimum window size. The UI can be resized, but not below these values,
# otherwise the controls and side panel become unreadable.
MIN_WINDOW_WIDTH = 1180
MIN_WINDOW_HEIGHT = 800

# Logical grid size. The grid renderer uses these values together with the
# current cell size to compute the pixel dimensions of the board.
GRID_ROWS = 25
GRID_COLS = 30

# Top / bottom bars use compact values on smaller windows.
TOP_PANEL_HEIGHT_LARGE = 150
TOP_PANEL_HEIGHT_COMPACT = 136

BOTTOM_PANEL_HEIGHT_LARGE = 72
BOTTOM_PANEL_HEIGHT_COMPACT = 60

# Shared spacing values for the responsive layout.
LEFT_MARGIN = 20
RIGHT_MARGIN = 20
TOP_GAP = 18
BOTTOM_GAP = 18
CONTENT_GAP = 20

# Bounds for the side information panel.
MIN_SIDE_PANEL_WIDTH = 420
MAX_SIDE_PANEL_WIDTH = 560

# Bounds for the grid cell size. Larger windows can grow the board; smaller
# windows shrink it, but never below the minimum size.
MAX_CELL_SIZE = 30
MIN_CELL_SIZE = 16

# Weight brush rules. Note that 1 is the "default" traversal cost.
MIN_WEIGHT = -9
MAX_WEIGHT = 9
DEFAULT_BRUSH_WEIGHT = 5


@dataclass(frozen=True)
class Layout:
    """Resolved pixel measurements for the current window.

    The app computes one :class:`Layout` whenever the window is created or
    resized. Renderer and input code then consume this object instead of
    re-computing UI geometry on every call.
    """

    window_width: int
    window_height: int
    top_panel_height: int
    bottom_panel_height: int
    grid_rows: int
    grid_cols: int
    cell_size: int
    grid_offset_x: int
    grid_offset_y: int
    grid_width: int
    grid_height: int
    side_panel_x: int
    side_panel_y: int
    side_panel_width: int
    side_panel_height: int


def build_initial_window_size(display_width: int, display_height: int) -> tuple[int, int]:
    """Choose a safe initial window size for the detected monitor.

    The returned size is clamped between the preferred size and the minimum size
    while leaving a safety margin for borders, taskbars, and desktop chrome.
    """
    width = min(
        PREFERRED_WINDOW_WIDTH,
        max(MIN_WINDOW_WIDTH, display_width - INITIAL_WINDOW_MARGIN_X),
    )
    height = min(
        PREFERRED_WINDOW_HEIGHT,
        max(MIN_WINDOW_HEIGHT, display_height - INITIAL_WINDOW_MARGIN_Y),
    )
    return width, height


def build_layout(window_width: int, window_height: int) -> Layout:
    """Convert the current window size into concrete UI measurements.

    The layout builder is responsible for the "responsive" behavior of the app:
    as the window changes, it decides how large the cells can be, how wide the
    side panel should be, and where the whole content block should be placed.
    """
    window_width = max(MIN_WINDOW_WIDTH, window_width)
    window_height = max(MIN_WINDOW_HEIGHT, window_height)

    compact = window_width < 1300 or window_height < 860
    top_panel_height = TOP_PANEL_HEIGHT_COMPACT if compact else TOP_PANEL_HEIGHT_LARGE
    bottom_panel_height = BOTTOM_PANEL_HEIGHT_COMPACT if compact else BOTTOM_PANEL_HEIGHT_LARGE

    # Give the side panel a responsive width, but keep it within readable bounds.
    side_panel_width = int(window_width * 0.36)
    side_panel_width = max(MIN_SIDE_PANEL_WIDTH, min(MAX_SIDE_PANEL_WIDTH, side_panel_width))

    # The current cell size is limited both by horizontal space and by vertical
    # space. We choose the smaller of the two so the grid always fits.
    max_cell_by_width = max(
        1,
        (
            window_width
            - LEFT_MARGIN
            - RIGHT_MARGIN
            - CONTENT_GAP
            - side_panel_width
        ) // GRID_COLS,
    )
    max_cell_by_height = max(
        1,
        (
            window_height
            - top_panel_height
            - bottom_panel_height
            - TOP_GAP
            - BOTTOM_GAP
        ) // GRID_ROWS,
    )

    cell_size = min(MAX_CELL_SIZE, max_cell_by_width, max_cell_by_height)
    cell_size = max(MIN_CELL_SIZE, cell_size)

    grid_width = GRID_COLS * cell_size
    grid_height = GRID_ROWS * cell_size

    # Center the grid + side panel block as a single piece of content.
    content_width = grid_width + CONTENT_GAP + side_panel_width
    content_left = max(LEFT_MARGIN, (window_width - content_width) // 2)

    grid_offset_x = content_left
    grid_offset_y = top_panel_height + TOP_GAP

    side_panel_x = grid_offset_x + grid_width + CONTENT_GAP
    side_panel_y = grid_offset_y
    side_panel_width = window_width - side_panel_x - RIGHT_MARGIN
    side_panel_height = window_height - bottom_panel_height - side_panel_y - BOTTOM_GAP

    return Layout(
        window_width=window_width,
        window_height=window_height,
        top_panel_height=top_panel_height,
        bottom_panel_height=bottom_panel_height,
        grid_rows=GRID_ROWS,
        grid_cols=GRID_COLS,
        cell_size=cell_size,
        grid_offset_x=grid_offset_x,
        grid_offset_y=grid_offset_y,
        grid_width=grid_width,
        grid_height=grid_height,
        side_panel_x=side_panel_x,
        side_panel_y=side_panel_y,
        side_panel_width=side_panel_width,
        side_panel_height=side_panel_height,
    )
