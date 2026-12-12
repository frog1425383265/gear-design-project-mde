"""Load the course solver as a library, then free the name ``gearbox``.

The parent project and python-gearbox both install a top-level package named
``gearbox``. This module imports the course package first, keeps the live
module objects, and removes those names from ``sys.modules`` so a later
``import gearbox`` receives python-gearbox. Import this module before any
python-gearbox import.
"""

import sys
from pathlib import Path

_PARENT = Path(__file__).resolve().parents[2]
_LOADED = False
COURSE = None


def load_course():
    """Return the course ``gearbox`` package object."""
    global _LOADED, COURSE
    if _LOADED:
        return COURSE
    if "gearbox" in sys.modules:
        raise RuntimeError("import basic.course before python-gearbox")
    sys.path.insert(0, str(_PARENT))
    try:
        import gearbox.basis
        import gearbox.design
        import gearbox.factors
        import gearbox.geometry
    finally:
        sys.path.remove(str(_PARENT))
    COURSE = sys.modules["gearbox"]
    for name in list(sys.modules):
        if name == "gearbox" or name.startswith("gearbox."):
            del sys.modules[name]
    _LOADED = True
    return COURSE


COURSE = load_course()
