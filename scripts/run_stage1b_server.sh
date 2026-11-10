#!/usr/bin/env bash
set -euo pipefail
PROJECT3_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT3_PYTHON="$PROJECT3_ROOT/envs/framewise/bin/python"
if [[ $# -gt 1 || ( $# -eq 1 && "$1" != "--smoke-only" && "$1" != "--pilot-70" ) ]]; then
    printf 'Usage: bash scripts/run_stage1b_server.sh [--smoke-only | --pilot-70]\n'
    exit 2
fi
export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}"
export OMP_NUM_THREADS=4
export MKL_NUM_THREADS=4
mkdir -p "$PROJECT3_ROOT/logs"
PROJECT3_RUN="$(date -u +%Y%m%dT%H%M%SZ)"
exec > >(tee -a "$PROJECT3_ROOT/logs/stage1b_$PROJECT3_RUN.log") 2>&1
test -x "$PROJECT3_PYTHON" || { printf 'Run setup_framewise_server.sh first.\n'; exit 1; }
nvidia-smi
if [[ "${1:-}" == "--pilot-70" ]]; then
    printf 'Provisional trial: process the existing 70 frames without duplication. This does not complete the course requirement.\n'
    "$PROJECT3_PYTHON" "$PROJECT3_ROOT/scripts/framewise_baseline.py" \
        --frames 70 --pilot --output "$PROJECT3_ROOT/outputs/dav2_pilot70_$PROJECT3_RUN"
    exit 0
fi
"$PROJECT3_PYTHON" "$PROJECT3_ROOT/scripts/framewise_baseline.py" \
    --frames 1 --output "$PROJECT3_ROOT/outputs/dav2_smoke_$PROJECT3_RUN"
if [[ "${1:-}" == "--smoke-only" ]]; then
    printf 'SMOKE_OK: One-frame validation only; Part 1-B is not complete.\n'
    exit 0
fi
"$PROJECT3_PYTHON" - "$PROJECT3_ROOT" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
sys.path.insert(0,str(root/'scripts'))
from framewise_baseline import read_first_frames
try:
    read_first_frames(root/'data/video/davis_rollercoaster.mp4',100,640)
except ValueError as exc:
    raise SystemExit(f'COURSE_CLIP_CHECK_FAILED: {exc}. The smoke test passed, but the formal '
                     '100-frame run cannot proceed. Confirm the course video source; do not repeat frames.')
PY
"$PROJECT3_PYTHON" "$PROJECT3_ROOT/scripts/framewise_baseline.py" \
    --frames 100 --output "$PROJECT3_ROOT/outputs/dav2_100_$PROJECT3_RUN"
printf 'Part 1-B run completed. Inspect the saved comparison video before final acceptance.\n'
