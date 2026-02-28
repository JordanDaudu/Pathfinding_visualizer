"""Application entry point.

Run this module to launch the visualizer in normal desktop mode.
The actual app logic lives in :mod:`app`, while this file stays intentionally
small so packaging tools like PyInstaller have a clean starting script.
"""

from app import PathfindingApp


if __name__ == "__main__":
    PathfindingApp().run()
