"""JSON API for the converter."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from stochastic_unification.schemas import (
    RenderRequest,
    SystemList,
    SystemView,
)
from stochastic_unification.systems import registry
from stochastic_unification.validation import InvalidInput, normalize_input_latex

router = APIRouter(prefix="/api", tags=["conversion"])

PHASE = "Phase 01"


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "phase": PHASE}


@router.get("/systems", response_model=SystemList)
def list_systems() -> SystemList:
    systems = [system.manifest for system in registry.all()]
    return SystemList(
        systems=systems,
        default_system=registry.default.id,
        phase=PHASE,
    )


@router.get("/systems/{system_id}", response_model=SystemView)
def get_system(system_id: str) -> SystemView:
    system = registry.get(system_id)
    if system is None:
        raise HTTPException(status_code=404, detail="Unknown equation system.")
    return system.render(
        system.default_inputs[system.default_mode],
        system.default_mode,
    )


@router.post("/systems/{system_id}/render", response_model=SystemView)
def render_system(system_id: str, payload: RenderRequest) -> SystemView:
    system = registry.get(system_id)
    if system is None:
        raise HTTPException(status_code=404, detail="Unknown equation system.")

    try:
        input_latex = normalize_input_latex(payload.input_latex)
    except InvalidInput as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "invalid_input", "message": str(exc)},
        ) from exc

    return system.render(input_latex, payload.mode, payload.edited_from)
