#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${VIDEO_PYTHON:-python3.12}"
"$PYTHON" -c 'import sys; assert sys.version_info[:2] == (3, 12), "VDA profile requires Python 3.12"'
# Never edit or inherit the frozen framewise/UniDepth environments.
if [[ -L "$ROOT/envs/video" ]]; then
  echo 'Refusing a symlink environment; use an independent envs/video' >&2
  exit 1
fi
if [[ ! -e "$ROOT/envs/video" ]]; then
  "$PYTHON" -m venv "$ROOT/envs/video"
fi
"$ROOT/envs/video/bin/python" -c 'import sys, pathlib; assert sys.prefix != sys.base_prefix and sys.version_info[:2] == (3, 12); assert "include-system-site-packages = false" in (pathlib.Path(sys.prefix)/"pyvenv.cfg").read_text().lower()'
"$ROOT/envs/video/bin/python" -m pip install -r "$ROOT/requirements-video.txt"
"$ROOT/envs/video/bin/python" -m pip check
"$ROOT/envs/video/bin/python" "$ROOT/scripts/vda_assets.py"
"$ROOT/envs/video/bin/python" -m pip freeze > "$ROOT/envs/video/pip_freeze.txt"
"$ROOT/envs/video/bin/python" -c 'import torch, torchvision; print("VDA_ENV", torch.__version__, torchvision.__version__, "CUDA available:", torch.cuda.is_available())'
