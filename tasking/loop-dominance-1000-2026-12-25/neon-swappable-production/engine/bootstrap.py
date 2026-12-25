"""
engine/bootstrap.py — Zero-config interpreter & Cairo dynamic library bootstrap.

Allows Moth (Linux VM) and Neon (macOS M4) to run bare `python3 press.py ...` or `./press ...`
even when system `python3` lacks third-party wheels by seamlessly re-execing into the nearest
project `.venv` and configuring Homebrew / Linux `libcairo` paths before importing `cairocffi`.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def ensure_venv_and_cairo() -> None:
    if Path("/opt/homebrew/lib/libcairo.2.dylib").exists():
        cur = os.environ.get("DYLD_FALLBACK_LIBRARY_PATH", "")
        if "/opt/homebrew/lib" not in cur:
            os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = (
                f"/opt/homebrew/lib:{cur}" if cur else "/opt/homebrew/lib"
            )

    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
        return
    except ImportError:
        pass

    if os.environ.get("_LOOP_PRESS_REEXEC_PID") == str(os.getpid()):
        raise RuntimeError(
            "Missing Python dependencies (numpy, Pillow, cairocffi, opencv-python-headless). "
            f"Run: bash {ROOT_DIR / 'setup_venv.sh'}"
        )

    candidates = [
        os.environ.get("LOOP_PYTHON", ""),
        str(ROOT_DIR / ".venv" / "bin" / "python"),
        str(ROOT_DIR.parent / "carbon-swappable-engines" / ".venv" / "bin" / "python"),
        str(ROOT_DIR.parent.parent / "magic-loop-factory-2026-12-23" / ".venv" / "bin" / "python"),
        str(Path.home() / ".gemini" / "antigravity" / "scratch" / "videopress" / ".venv-autopilot" / "bin" / "python"),
    ]
    for cand in candidates:
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            if os.path.realpath(cand) != os.path.realpath(sys.executable):
                env = dict(os.environ)
                env["_LOOP_PRESS_REEXEC_PID"] = str(os.getpid())
                os.execve(cand, [cand, *sys.argv], env)

    raise RuntimeError(
        "No prebuilt .venv found and system python3 lacks numpy/Pillow. "
        f"Run `bash {ROOT_DIR / 'setup_venv.sh'}` once first."
    )


def import_cairo():
    ensure_venv_and_cairo()
    try:
        import cairo  # type: ignore
        return cairo
    except ImportError:
        import cairocffi as cairo  # type: ignore
        try:
            cairo.install_as_pycairo()
        except Exception:
            pass
        return cairo
