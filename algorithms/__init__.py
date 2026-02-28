"""Auto-load all algorithm modules so new files self-register.

Importing this package is enough to populate ``ALGORITHM_REGISTRY`` because each
module calls the registration decorator at import time.
"""

from importlib import import_module
from pathlib import Path

from .base import ALGORITHM_REGISTRY


# Helper-only modules that should not be treated as runnable algorithms.
_IGNORED_MODULES = {"__init__", "base", "common"}


def _load_algorithm_modules() -> None:
    """Import every algorithm module in this package except helper modules."""
    package_dir = Path(__file__).resolve().parent

    for path in package_dir.glob("*.py"):
        module_name = path.stem
        if module_name in _IGNORED_MODULES:
            continue
        import_module(f"{__name__}.{module_name}")


_load_algorithm_modules()

__all__ = ["ALGORITHM_REGISTRY"]
