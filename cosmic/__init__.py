"""
🌌 COSMIC - Computational System with Modular Intelligence and Convergence

Langage de programmation par émergence physique.

Author: DAOUDA Abdoul Anzize
Studio: Nexus Studio
Email: nexusstudio100@gmail.com
License: MIT
Version: 0.1.1
"""

__version__ = "0.1.1"
__author__ = "DAOUDA Abdoul Anzize"
__email__ = "nexusstudio100@gmail.com"
__studio__ = "Nexus Studio"

# Core primitives
from .core import (
    Entity,
    EntityGroup,
    Orchestrator
)

# Physical laws
from .laws import (
    Law,
    Attraction,
    Repulsion,
    Cooling,
    Alignment,
    CustomLaw,
    CompositeLaw,
    GoalLaw
)

# Universal engine
from .engine import (
    evolve,
    run,
    simulate,
    quick_solve,
    measure_convergence
)

# Public API
__all__ = [
    '__version__',
    '__author__',
    '__email__',
    '__studio__',
    'Entity',
    'EntityGroup',
    'Orchestrator',
    'Law',
    'Attraction',
    'Repulsion',
    'Cooling',
    'Alignment',
    'CustomLaw',
    'CompositeLaw',
    'GoalLaw',
    'evolve',
    'run',
    'simulate',
    'quick_solve',
    'measure_convergence',
]
