"""Serialisable shapes shared by the API and the browser client."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

DriftMode = Literal["force", "potential"]


class FormulaSegment(BaseModel):
    """A piece of a formula line.

    ``drift`` segments are rendered as the editable drift field. Everything
    else is fixed LaTeX owned by the equation system definition.
    """

    kind: Literal["math", "drift"]
    latex: str


class FormulaLine(BaseModel):
    label: str | None = None
    segments: list[FormulaSegment]
    indent: bool = False


class EquationView(BaseModel):
    id: str
    role: str
    eyebrow: str
    title: str
    subtitle: str = ""
    accent: Literal["jade", "ochre"]
    lines: list[FormulaLine]


class DriftModeView(BaseModel):
    id: DriftMode
    label: str
    symbol: str
    default_latex: str


class DriftView(BaseModel):
    mode: DriftMode
    input_latex: str
    latex: str
    label: str
    input_symbol: str
    modes: list[DriftModeView]
    symbol: str = "b"
    arguments: list[str] = Field(default_factory=lambda: ["x", "p"])
    edited_from: str | None = None


class ParameterView(BaseModel):
    symbol: str
    name: str
    note: str


class SystemView(BaseModel):
    id: str
    ordinal: str
    phase: str
    title: str
    display_title: str
    subtitle: str
    description: str
    equations: list[EquationView]
    drift: DriftView
    parameters: list[ParameterView]


class SystemManifest(BaseModel):
    id: str
    ordinal: str
    title: str
    subtitle: str
    status: Literal["available", "planned"] = "available"


class SystemList(BaseModel):
    systems: list[SystemManifest]
    default_system: str
    phase: str


class RenderRequest(BaseModel):
    mode: DriftMode
    input_latex: str
    edited_from: str | None = Field(default=None, max_length=64)
