"""Equation systems are imported here so their registration runs once."""

# Importing a module is the only registration step for a new system.
from . import underdamped as _underdamped  # noqa: F401
from .base import EquationSystem, registry

__all__ = ["EquationSystem", "registry"]
