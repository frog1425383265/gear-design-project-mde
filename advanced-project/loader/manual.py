"""Load the manual solver as a library, then free the name ``gearbox``.

``manual-solution`` and python-gearbox both install a top-level package named
``gearbox``. This module imports the manual package first, keeps the live
module objects, and removes those names from ``sys.modules`` so a later
``import gearbox`` receives python-gearbox. Import this module before any
python-gearbox import.
"""

import sys
from pathlib import Path

_MANUAL = Path(__file__).resolve().parents[2] / "manual-solution"
_LOADED = False
MANUAL = None


def load_manual():
    """Return the manual ``gearbox`` package object."""
    global _LOADED, MANUAL
    if _LOADED:
        return MANUAL
    if "gearbox" in sys.modules:
        raise RuntimeError("import loader.manual before python-gearbox")
    sys.path.insert(0, str(_MANUAL))
    try:
        import gearbox.basis
        import gearbox.design
        import gearbox.factors
        import gearbox.geometry
    finally:
        sys.path.remove(str(_MANUAL))
    MANUAL = sys.modules["gearbox"]
    for name in list(sys.modules):
        if name == "gearbox" or name.startswith("gearbox."):
            del sys.modules[name]
    _LOADED = True
    return MANUAL


MANUAL = load_manual()
