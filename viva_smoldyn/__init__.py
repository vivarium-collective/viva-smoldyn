"""viva-smoldyn: Process-bigraph wrapper for Smoldyn spatial stochastic simulator."""

from viva_smoldyn.processes import SmoldynHybridProcess, SmoldynProcess, hybrid_available
from viva_smoldyn.composites import make_smoldyn_document
from viva_smoldyn.core import build_core

__all__ = [
    'SmoldynProcess',
    'SmoldynHybridProcess',
    'make_smoldyn_document',
    'build_core',
    'hybrid_available',
    'HybridGrid',
]


def __getattr__(name):
    """Lazily expose the fork-only ``HybridGrid`` for consumers that build grids
    directly, without importing ``smoldyn`` at package-import time (it is optional
    and, in a light install, lacks the hybrid API). Gate on ``hybrid_available()``
    first; accessing ``HybridGrid`` without the fork raises ``AttributeError``.
    """
    if name == 'HybridGrid':
        import smoldyn._smoldyn as _smoldyn
        return _smoldyn.HybridGrid
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
