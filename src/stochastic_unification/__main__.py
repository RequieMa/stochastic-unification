"""Command line entry point."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import uvicorn

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _docs_are_stale() -> bool:
    site_index = PROJECT_ROOT / "site" / "index.html"
    if not site_index.exists():
        return True
    sources = [PROJECT_ROOT / "zensical.toml"]
    sources.extend(
        path for path in (PROJECT_ROOT / "docs").rglob("*") if path.is_file()
    )
    latest = max(
        (path.stat().st_mtime for path in sources if path.exists()),
        default=0,
    )
    return latest > site_index.stat().st_mtime


def build_docs_if_needed(force: bool = False) -> bool:
    """Build the Zensical site when its sources are newer than the output.

    The docs are an optional part of a source checkout: if Zensical is not
    available (for example in a slim production image), the app still serves
    the converter and shows a build hint at /documentation/.
    """

    if not force and not _docs_are_stale():
        return True

    executable = shutil.which("zensical")
    command = [executable] if executable else [sys.executable, "-m", "zensical"]
    try:
        completed = subprocess.run(
            [*command, "build"],
            cwd=PROJECT_ROOT,
            check=False,
            capture_output=True,
            text=True,
            timeout=180,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"· Documentation not rebuilt: {exc}", file=sys.stderr, flush=True)
        return False

    if completed.returncode != 0:
        message = (completed.stderr or completed.stdout).strip()
        print(f"· Documentation build failed:\n{message}", file=sys.stderr, flush=True)
        return False
    print("· Documentation built at /documentation/", flush=True)
    return True


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="stochastic-unification",
        description="Serve the SDE ⇄ Fokker–Planck converter.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind address.")
    parser.add_argument("--port", type=int, default=8000, help="Bind port.")
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Reload the server when Python source files change.",
    )
    parser.add_argument(
        "--no-docs-build",
        action="store_true",
        help="Do not rebuild the Zensical documentation before starting.",
    )
    args = parser.parse_args(argv)

    if not args.no_docs_build:
        build_docs_if_needed()

    # Keep module-level app importable; reload requires the import string.
    os.environ.setdefault("SU_PROJECT_ROOT", str(PROJECT_ROOT))
    uvicorn.run(
        "stochastic_unification.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        reload_dirs=[str(PROJECT_ROOT / "src")] if args.reload else None,
        log_level="info",
    )


if __name__ == "__main__":
    main()
