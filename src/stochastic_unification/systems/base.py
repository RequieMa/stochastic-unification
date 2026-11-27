"""The extension point for every equation system in the converter."""

from __future__ import annotations

from abc import ABC, abstractmethod

from stochastic_unification.schemas import (
    DriftMode,
    EquationView,
    SystemManifest,
    SystemView,
)


def math(latex: str) -> dict[str, str]:
    return {"kind": "math", "latex": latex}


def drift() -> dict[str, str]:
    return {"kind": "drift", "latex": ""}


class EquationSystem(ABC):
    """Base class for a family of equivalent representations.

    A new system declares its drift-mode defaults and builds its equation
    cards. The API, validation, UI and documentation shell are shared.
    """

    id: str
    ordinal: str
    title: str
    subtitle: str
    description: str
    default_mode: DriftMode = "force"
    default_inputs: dict[str, str]

    @property
    def manifest(self) -> SystemManifest:
        return SystemManifest(
            id=self.id,
            ordinal=self.ordinal,
            title=self.title,
            subtitle=self.subtitle,
        )

    @abstractmethod
    def render(
        self,
        input_latex: str,
        mode: DriftMode,
        edited_from: str | None = None,
    ) -> SystemView:
        """Render every representation for the selected drift specification."""


class SystemRegistry:
    """Tiny ordered registry; importing a system module registers it."""

    def __init__(self) -> None:
        self._systems: dict[str, EquationSystem] = {}

    def register(self, system: EquationSystem) -> EquationSystem:
        if system.id in self._systems:
            raise ValueError(f"Equation system already registered: {system.id}")
        self._systems[system.id] = system
        return system

    def get(self, system_id: str) -> EquationSystem | None:
        return self._systems.get(system_id)

    def all(self) -> list[EquationSystem]:
        return sorted(self._systems.values(), key=lambda item: item.ordinal)

    @property
    def default(self) -> EquationSystem:
        systems = self.all()
        if not systems:
            raise RuntimeError("No equation systems have been registered.")
        return systems[0]


registry = SystemRegistry()


def equation_card(
    *,
    id: str,
    role: str,
    eyebrow: str,
    title: str,
    accent: str,
    lines: list[dict],
    subtitle: str = "",
) -> EquationView:
    """Validate a card definition through the public schema on construction."""

    return EquationView(
        id=id,
        role=role,
        eyebrow=eyebrow,
        title=title,
        subtitle=subtitle,
        accent=accent,
        lines=lines,
    )
