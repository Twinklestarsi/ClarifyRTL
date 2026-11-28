#!/usr/bin/env python3
"""Run the core pipeline with a configured C1 checkpoint."""

import os
import subprocess
import sys
from pathlib import Path

from deployment.assets import PROJECT_ROOT, pipeline_arguments


def main():
    os.environ.setdefault("PYTHONNOUSERSITE", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("MKL_NUM_THREADS", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

    workspace = os.environ.get("CLARIFY_RTL_WORKSPACE")
    model_root = Path(workspace).expanduser() / "clarify_rtl" if workspace else PROJECT_ROOT
    try:
        arguments = pipeline_arguments(sys.argv[1:], model_root)
    except (ValueError, FileNotFoundError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    entrypoint = PROJECT_ROOT / "main.py"
    if not entrypoint.is_file():
        entrypoint = entrypoint.with_suffix(".pyc")
    return subprocess.run([sys.executable, str(entrypoint), *arguments]).returncode


if __name__ == "__main__":
    raise SystemExit(main())
