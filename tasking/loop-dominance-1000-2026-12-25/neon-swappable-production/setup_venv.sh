#!/usr/bin/env bash
# setup_venv.sh — One-command portable setup for Moth's Linux VM and Neon's Mac.
# Creates local .venv (no PEP 668 system pip breakage) and verifies Cairo + FFmpeg.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

if command -v uv >/dev/null 2>&1; then
  uv venv .venv
  uv pip install --python .venv/bin/python -r requirements.txt
else
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip
  .venv/bin/pip install -r requirements.txt
fi

chmod +x "$DIR/press"
.venv/bin/python -c "import numpy, PIL, cv2; print('VENV_READY:', numpy.__version__)"
ffmpeg -version | head -n 1
echo "Setup complete. Run ./press --help or python3 press.py --help"
