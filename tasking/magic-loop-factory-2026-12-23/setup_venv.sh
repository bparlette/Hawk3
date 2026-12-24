#!/usr/bin/env bash
# Reproducible venv for Magic Loop Factory (macOS M4 + Linux).
set -euo pipefail
cd "$(dirname "$0")"
if [ "$(uname)" = "Darwin" ]; then
  command -v brew >/dev/null && brew list cairo >/dev/null 2>&1 || brew install cairo pkg-config || true
  export PKG_CONFIG_PATH="$(brew --prefix 2>/dev/null)/lib/pkgconfig:${PKG_CONFIG_PATH:-}"
fi
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
# cairocffi-as-cairo shim so `import cairo` works with zero C compiler
SITE=$(.venv/bin/python -c "import site;print(site.getsitepackages()[0])")
cat > "$SITE/sitecustomize.py" <<'PY'
try:
    import cairocffi, sys
    cairocffi.install_as_pycairo()
except Exception:
    pass
PY
.venv/bin/python -c "import cairo, pymunk, numpy, PIL; print('venv OK: cairo/pymunk/numpy/Pillow')"
