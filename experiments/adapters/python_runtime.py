"""Resolve experiment code, workspace files, and child interpreters."""

import os
import sys
from pathlib import Path

# External shared environment in the surrounding workspace, outside ClarifyRTL.
EXTERNAL_PYTHON = Path(
    "/nas2nfs/homes/2531930/ONE-TURN/dac2026_c1/.venv_c1/bin/python"
)
REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_ROOT = Path(os.environ.get("CLARIFY_RTL_RUNTIME_ROOT") or REPO_ROOT).expanduser().resolve()
WORKSPACE = Path(os.environ.get("CLARIFY_RTL_WORKSPACE") or REPO_ROOT).expanduser().resolve()
EXPERIMENTS = WORKSPACE / "experiments"
RUNTIME_EXPERIMENTS = RUNTIME_ROOT / "experiments"


def runtime_asset(relative: str) -> Path:
    candidate = WORKSPACE / relative
    return candidate if candidate.exists() else RUNTIME_ROOT / relative


def python_script(source: Path) -> str:
    if source.is_file():
        return str(source)
    bytecode = source.with_suffix(".pyc")
    if bytecode.is_file():
        return str(bytecode)
    raise FileNotFoundError(f"Python entry point not found: {source} or {bytecode}")


def python_executable() -> str:
    override = os.environ.get("CLARIFY_RTL_PYTHON")
    if override:
        if os.sep in override:
            return str(Path(override).expanduser().absolute())
        return override
    if not os.environ.get("CLARIFY_RTL_RUNTIME_ROOT") and EXTERNAL_PYTHON.is_file():
        return str(EXTERNAL_PYTHON)
    return sys.executable
