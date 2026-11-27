"""FastAPI application: API, single-page frontend, and built documentation."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from stochastic_unification import __version__
from stochastic_unification.api import router

PROJECT_ROOT = Path(__file__).resolve().parents[2]
WEB_DIR = Path(os.environ.get("SU_WEB_DIR", PROJECT_ROOT / "web")).resolve()
DOCS_SITE_DIR = Path(
    os.environ.get("SU_DOCS_SITE_DIR", PROJECT_ROOT / "site")
).resolve()

_UNBUILT_DOCS = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>推导文档 · Stochastic Unification</title>
  <style>
    :root { color-scheme: light dark; font-family: ui-sans-serif, system-ui, sans-serif; }
    body { margin: 0; min-height: 100vh; display: grid; place-items: center;
            background: #f4f1e9; color: #17201c; }
    main { max-width: 34rem; padding: 2.5rem; }
    .mark { font: 600 0.7rem/1 ui-monospace, monospace; letter-spacing: .16em;
             text-transform: uppercase; color: #24715e; }
    h1 { font-family: ui-serif, Georgia, serif; font-size: 2rem; font-weight: 500;
          margin: .9rem 0 .75rem; }
    p { line-height: 1.75; color: #45534c; }
    code { background: #e4e0d4; border-radius: .35rem; padding: .15rem .4rem;
            font-size: .9em; }
    a { color: #24715e; }
    @media (prefers-color-scheme: dark) {
      body { background: #121714; color: #eef1eb; }
      p { color: #aebbb3; }
      code { background: #26302a; }
      a { color: #8fd6bf; }
    }
  </style>
</head>
<body>
  <main>
    <div class="mark">Documentation · Zensical</div>
    <h1>推导文档还没有构建。</h1>
    <p>运行 <code>uv run zensical build</code>（或重启
       <code>uv run stochastic-unification</code>），然后刷新此页。
       文档源文件位于 <code>docs/</code>。</p>
    <p><a href="/">← 返回转换器</a></p>
  </main>
</body>
</html>
"""


def create_app(
    *,
    web_dir: Path | str | None = None,
    docs_dir: Path | str | None = None,
) -> FastAPI:
    """Application factory, with injectable static roots for tests."""

    web_root = Path(web_dir).resolve() if web_dir else WEB_DIR
    docs_root = Path(docs_dir).resolve() if docs_dir else DOCS_SITE_DIR
    index_file = web_root / "index.html"
    assets_dir = web_root / "assets"

    if not index_file.is_file():
        raise RuntimeError(f"Frontend index not found: {index_file}")

    app = FastAPI(
        title="Stochastic Unification",
        description=(
            "A symbolic bridge between stochastic differential equations and "
            "Fokker–Planck equations."
        ),
        version=__version__,
        docs_url=None,
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.state.web_dir = web_root
    app.state.docs_dir = docs_root

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        if request.url.path.startswith("/api/"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    app.include_router(router)

    @app.get("/", include_in_schema=False)
    async def index() -> FileResponse:
        return FileResponse(
            index_file,
            media_type="text/html; charset=utf-8",
            headers={"Cache-Control": "no-cache"},
        )

    @app.get("/favicon.svg", include_in_schema=False)
    async def favicon() -> FileResponse:
        return FileResponse(assets_dir / "favicon.svg", media_type="image/svg+xml")

    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    built_docs = (docs_root / "index.html").is_file()
    if built_docs:
        # Zensical uses a static asset root relative to site_url; see
        # zensical.toml for the /documentation/ base path.
        app.mount(
            "/documentation",
            StaticFiles(directory=docs_root, html=True),
            name="documentation",
        )
    else:

        @app.get("/documentation", include_in_schema=False)
        @app.get("/documentation/", include_in_schema=False)
        @app.get("/documentation/{doc_path:path}", include_in_schema=False)
        async def unavailable_docs(doc_path: str = "") -> HTMLResponse:
            return HTMLResponse(_UNBUILT_DOCS, status_code=503)

    return app


app = create_app()
