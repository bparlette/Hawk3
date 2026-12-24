#!/usr/bin/env bash
# setup_venv.sh — reproducible Magic Loop Factory venv (macOS M4 + Linux).
#
# Installs requirements.txt (numpy, Pillow, pymunk, scipy, opencv-headless,
# cairocffi) into ./.venv and makes `import cairo` work one of two ways:
#   1. Preferred: real pycairo built against system cairo. On macOS that means
#      Homebrew cairo + pkg-config wired via PKG_CONFIG_PATH (below).
#   2. Fallback: cairocffi shimmed as pycairo via sitecustomize.py
#      (cairocffi.install_as_pycairo) — zero C compiler needed, still needs the
#      libcairo shared library at runtime (brew cairo on macOS).
# Idempotent: reuses an existing .venv unless --force is given.
# Usage: bash setup_venv.sh [--force]
set -euo pipefail
cd "$(dirname "$0")"

FORCE=0
[ "${1:-}" = "--force" ] && FORCE=1

# --- system cairo (macOS: Homebrew; Linux: distro package, best effort) ---
if [ "$(uname)" = "Darwin" ]; then
  if command -v brew >/dev/null 2>&1; then
    brew list cairo >/dev/null 2>&1 || brew install cairo
    brew list pkg-config >/dev/null 2>&1 || brew install pkg-config
    BREW_PREFIX="$(brew --prefix)"
    export PKG_CONFIG_PATH="$BREW_PREFIX/lib/pkgconfig:$BREW_PREFIX/opt/cairo/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
    export DYLD_FALLBACK_LIBRARY_PATH="$BREW_PREFIX/lib:${DYLD_FALLBACK_LIBRARY_PATH:-}"
    echo "macOS cairo: $(pkg-config --modversion cairo 2>/dev/null || echo 'pkg-config cannot see cairo yet')"
  else
    echo "WARNING: Homebrew not found; pycairo build will likely fail, cairocffi shim needs libcairo." >&2
  fi
elif ! pkg-config --exists cairo 2>/dev/null; then
  echo "NOTE: pkg-config cannot see cairo (Debian/Ubuntu: sudo apt install libcairo2-dev pkg-config)." >&2
  echo "      Continuing — the cairocffi shim only needs the libcairo runtime." >&2
fi

# --- pick a Python >= 3.11 (pinned numpy/Pillow need it); prefer 3.12 ---
PYBIN=""
for cand in python3.12 python3.13 python3.11 python3; do
  if command -v "$cand" >/dev/null 2>&1; then PYBIN="$cand"; break; fi
done
[ -n "$PYBIN" ] || { echo "ERROR: no python3 found" >&2; exit 1; }
echo "Using $PYBIN ($($PYBIN --version 2>&1))"

if [ "$FORCE" = 1 ]; then rm -rf .venv; fi
if [ ! -x .venv/bin/python ]; then
  if command -v uv >/dev/null 2>&1; then
    uv venv --python 3.12 .venv || "$PYBIN" -m venv .venv
  else
    "$PYBIN" -m venv .venv
  fi
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

# --- cairo: try real pycairo first, fall back to the cairocffi shim ---
SITE="$(.venv/bin/python -c 'import site; print(site.getsitepackages()[0])')"
rm -f "$SITE/sitecustomize.py"
if .venv/bin/python -m pip install pycairo >/dev/null 2>&1 \
   && .venv/bin/python -c 'import cairo' >/dev/null 2>&1; then
  echo "cairo: real pycairo $(.venv/bin/python -c 'import cairo; print(cairo.version)')"
else
  echo "cairo: pycairo unavailable, installing cairocffi-as-pycairo shim"
  cat > "$SITE/sitecustomize.py" <<'PY'
try:
    import cairocffi
    cairocffi.install_as_pycairo()
except Exception:
    pass
PY
fi

.venv/bin/python - <<'PY'
import cairo, numpy, PIL, pymunk
print(f"venv OK: cairo={getattr(cairo, 'version', '?')} "
      f"numpy={numpy.__version__} Pillow={PIL.__version__} pymunk={pymunk.version}")
PY
echo "Done. Use .venv/bin/python for seam_check.py / synth_audio.py / 2D builds."
