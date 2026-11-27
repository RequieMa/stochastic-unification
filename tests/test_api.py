from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from stochastic_unification.app import WEB_DIR, app, create_app

SYSTEM = "/api/systems/underdamped-langevin"
DRIFT_CARDS = ("sde", "euler-maruyama", "fpe", "om-action", "msrjd-action")


@pytest.fixture()
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def card_by_role(payload: dict, role: str) -> dict:
    return next(card for card in payload["equations"] if card["role"] == role)


def drift_segments(payload: dict, role: str) -> list[dict]:
    card = card_by_role(payload, role)
    return [
        segment
        for line in card["lines"]
        for segment in line["segments"]
        if segment["kind"] == "drift"
    ]


def all_drift_segments(payload: dict) -> list[dict]:
    return [
        segment
        for card in payload["equations"]
        for line in card["lines"]
        for segment in line["segments"]
        if segment["kind"] == "drift"
    ]


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_system_manifest(client):
    response = client.get("/api/systems")
    assert response.status_code == 200
    payload = response.json()
    assert payload["default_system"] == "underdamped-langevin"
    assert [item["ordinal"] for item in payload["systems"]] == ["01"]
    assert payload["systems"][0]["status"] == "available"


def test_initial_model_has_eight_representations(client):
    response = client.get(SYSTEM)
    assert response.status_code == 200
    payload = response.json()
    assert payload["display_title"] == "欠阻尼系统"
    assert [card["role"] for card in payload["equations"]] == [
        "sde",
        "euler-maruyama",
        "fpe",
        "path-integral",
        "om-action",
        "msrjd-action",
        "monte-carlo",
        "moments",
    ]
    assert [card["title"] for card in payload["equations"]] == [
        "Langevin Equation",
        "Euler–Maruyama",
        "Fokker–Planck Equation",
        "Path Integral for FPE",
        "Onsager–Machlup Action",
        "MSRJD Action",
        "Monte Carlo for FPE",
        "Moments of x(t)",
    ]

    drift = payload["drift"]
    assert drift["mode"] == "force"
    assert drift["input_latex"] == "F(x)"
    assert drift["label"] == "非保守力 F(x)"
    assert drift["input_symbol"] == "F"
    assert drift["latex"] == r"-\gamma p + F(x)"
    assert drift["edited_from"] is None
    assert [mode["id"] for mode in drift["modes"]] == ["force", "potential"]
    assert [mode["default_latex"] for mode in drift["modes"]] == ["F(x)", "V(x)"]

    segments = all_drift_segments(payload)
    assert len(segments) == 5
    assert all(segment["latex"] == drift["latex"] for segment in segments)
    for role in ("path-integral", "monte-carlo", "moments"):
        assert drift_segments(payload, role) == []


def test_render_force_updates_all_drift_cards(client):
    force = r"-k x - \lambda x^3"
    response = client.post(
        f"{SYSTEM}/render",
        json={"mode": "force", "input_latex": force, "edited_from": "sde"},
    )
    assert response.status_code == 200
    payload = response.json()
    drift = payload["drift"]
    assert drift["mode"] == "force"
    assert drift["input_latex"] == force
    assert drift["label"] == "非保守力 F(x)"
    assert drift["latex"] == rf"-\gamma p - {force[1:].lstrip()}"
    assert drift["edited_from"] == "sde"

    for role in DRIFT_CARDS:
        segments = drift_segments(payload, role)
        assert len(segments) == 1
        assert segments[0]["latex"] == drift["latex"]

    fpe = card_by_role(payload, "fpe")
    assert fpe["lines"][1]["segments"][0]["latex"] == r"-\partial_p\bigl["
    assert fpe["lines"][1]["segments"][2]["latex"].startswith(r"\bigr]\rho")


def test_render_potential_mode(client):
    potential = r"\frac{1}{2}kx^2"
    response = client.post(
        f"{SYSTEM}/render",
        json={"mode": "potential", "input_latex": potential, "edited_from": "fpe"},
    )
    assert response.status_code == 200
    payload = response.json()
    drift = payload["drift"]
    assert drift["mode"] == "potential"
    assert drift["input_latex"] == potential
    assert drift["label"] == "标量势 V(x)"
    assert drift["input_symbol"] == "V"
    assert drift["latex"] == rf"-\gamma p - \partial_x\!\left[{potential}\right]"
    assert drift["edited_from"] == "fpe"
    assert all(
        segment["latex"] == drift["latex"]
        for segment in all_drift_segments(payload)
    )


def test_pasted_math_wrapper_is_normalized(client):
    response = client.post(
        f"{SYSTEM}/render",
        json={"mode": "force", "input_latex": r"$-kx$", "edited_from": "sde"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["drift"]["input_latex"] == "-kx"
    assert payload["drift"]["latex"] == r"-\gamma p - kx"


@pytest.mark.parametrize(
    "latex",
    [
        "",
        "x & y",
        r"\begin{align}x\end{align}",
        r"\href{https://example.com}{x}",
        "x^{2",
        "x" * 321,
    ],
)
def test_invalid_input_returns_structured_error(client, latex):
    response = client.post(
        f"{SYSTEM}/render",
        json={"mode": "force", "input_latex": latex, "edited_from": "sde"},
    )
    assert response.status_code == 422
    detail = response.json()["detail"]
    assert detail["code"] == "invalid_input"
    assert detail["message"]


def test_invalid_mode_is_rejected(client):
    response = client.post(
        f"{SYSTEM}/render",
        json={"mode": "something-else", "input_latex": "x", "edited_from": "sde"},
    )
    assert response.status_code == 422


def test_unknown_system(client):
    assert client.get("/api/systems/nope").status_code == 404
    response = client.post(
        "/api/systems/nope/render",
        json={"mode": "force", "input_latex": "x", "edited_from": "sde"},
    )
    assert response.status_code == 404


def test_frontend_and_local_math_assets(client):
    index = client.get("/")
    assert index.status_code == 200
    assert "Stochastic Unification" in index.text
    assert "非保守力" in index.text
    assert "标量势" in index.text
    assert 'href="/documentation/"' in index.text
    assert 'src="/assets/katex/katex.min.js"' in index.text
    assert "cdn." not in index.text

    assert client.get("/assets/styles.css").status_code == 200
    assert client.get("/assets/app.js").status_code == 200
    assert client.get("/assets/katex/katex.min.css").status_code == 200
    assert client.get("/favicon.svg").status_code == 200


def test_security_headers(client):
    response = client.get("/")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "SAMEORIGIN"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"


def test_api_is_not_cached(client):
    response = client.get("/api/systems")
    assert response.headers["cache-control"] == "no-store"


def test_unbuilt_docs_placeholder(tmp_path):
    isolated = create_app(web_dir=WEB_DIR, docs_dir=tmp_path)
    with TestClient(isolated) as test_client:
        response = test_client.get("/documentation/")
    assert response.status_code == 503
    assert "推导文档还没有构建" in response.text
    assert "{{" not in response.text
