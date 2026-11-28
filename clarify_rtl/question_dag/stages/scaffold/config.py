"""Configuration loading and path resolution for the experiment."""

from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "default.yaml"


def experiment_root() -> Path:
    """The question DAG directory that contains configs and templates."""
    return Path(__file__).resolve().parents[2]


def project_root() -> Path:
    """The clarify_rtl directory that owns the IR and compiler code."""
    return experiment_root().parent


def load_config(path: Path | str | None = None) -> dict[str, Any]:
    """Load YAML and resolve repository paths and question DAG assets."""
    repo_root = project_root().parent
    workspace = Path(os.environ.get("CLARIFY_RTL_WORKSPACE") or repo_root).expanduser().resolve()
    runtime = Path(os.environ.get("CLARIFY_RTL_RUNTIME_ROOT") or repo_root).expanduser().resolve()
    source = Path(path or DEFAULT_CONFIG).expanduser()
    if not source.is_absolute() and not source.is_file():
        source = next((root / source for root in (workspace, runtime, repo_root)
                       if (root / source).is_file()), source)
    config = yaml.safe_load(source.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError(f"config must be a mapping: {source}")
    config = copy.deepcopy(config)
    config["_source"] = str(source)
    run = config.setdefault("run", {})
    run.setdefault("output_root", "runs")
    for block, key in (
        (run, "case_root"),
        (run, "output_root"),
        (get(config, "phase_a.initial_ir"), "test_root"),
        (config.get("simulation"), "testbench_root"),
        (config.get("phase_c"), "repair_library"),
    ):
        if isinstance(block, dict) and block.get(key):
            value = Path(block[key])
            if not value.is_absolute():
                if key == "output_root":
                    value = Path(os.path.abspath(workspace / value))
                    if not value.is_relative_to(workspace):
                        raise ValueError("relative run.output_root must remain inside the workspace")
                else:
                    roots = (runtime,) if key == "test_root" else (workspace, runtime)
                    value = next((root / value for root in roots if (root / value).exists()),
                                 repo_root / value)
            block[key] = str(value)
    for section, key, default in (("site_model", "registry", "capability/sites.json"),
                                  ("site_model", "witnesses", "capability/witnesses"),
                                  ("site_model", "taxonomy", "templates/eight_categories.yaml"),
                                  ("capability", "matrix", "capability/matrix.json")):
        block = config.get(section)
        if isinstance(block, dict) and key in block:
            value = Path(block[key])
            if not value.is_absolute():
                block[key] = str(experiment_root() / value)
        elif isinstance(block, dict) and key == "registry":
            block[key] = str(experiment_root() / default)
    return config


def get(config: dict[str, Any], dotted: str, default: Any = None) -> Any:
    """``get(cfg, "site_model.require_local_diff", True)``."""
    node: Any = config
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node
