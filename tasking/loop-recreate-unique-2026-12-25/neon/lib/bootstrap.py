"""lib/bootstrap.py — Portable venv + Cairo bootstrap for Mac and Moth Linux VM."""

from __future__ import annotations

import os
import sys
from pathlib import Path

NEON_DIR = Path(__file__).resolve().parent.parent


def ensure_env() -> None:
    if Path("/opt/homebrew/lib/libcairo.2.dylib").exists():
        cur = os.environ.get("DYLD_FALLBACK_LIBRARY_PATH", "")
        if "/opt/homebrew/lib" not in cur:
            os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = f"/opt/homebrew/lib:{cur}" if cur else "/opt/homebrew/lib"

    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
        return
    except ImportError:
        pass

    if os.environ.get("_NEON_RECREATE_REEXEC_PID") == str(os.getpid()):
        raise RuntimeError("Missing numpy/Pillow/cairocffi. Install via requirements or local .venv.")

    cands = [
        os.environ.get("LOOP_PYTHON", ""),
        str(NEON_DIR / ".venv" / "bin" / "python"),
        str(NEON_DIR.parent.parent / "magic-loop-factory-2026-12-23" / ".venv" / "bin" / "python"),
        str(Path.home() / ".gemini" / "antigravity" / "scratch" / "videopress" / ".venv-autopilot" / "bin" / "python"),
    ]
    for cand in cands:
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            if os.path.realpath(cand) != os.path.realpath(sys.executable):
                env = dict(os.environ)
                env["_NEON_RECREATE_REEXEC_PID"] = str(os.getpid())
                os.execve(cand, [cand, *sys.argv], env)
    raise RuntimeError("No venv with numpy/Pillow/cairocffi found.")


def import_cairo():
    ensure_env()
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
