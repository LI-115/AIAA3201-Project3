#!/usr/bin/env bash
set -euo pipefail

PROJECT3_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_PYTHON="$PROJECT3_ROOT/envs/framewise/bin/python"
UNIDEPTH_ENV="$PROJECT3_ROOT/envs/unidepth"
SOURCE_ROOT="$PROJECT3_ROOT/third_party/UniDepth"
CHECKPOINT_ROOT="$PROJECT3_ROOT/checkpoints/unidepth-v2-vits14"

test -x "$BASE_PYTHON" || { printf 'Existing framewise environment missing.\n'; exit 1; }
test -f "$PROJECT3_ROOT/.unidepth_bundle_manifest.json" || {
    printf 'Extract project3_server_unidepth.tar.gz into the project root first.\n'; exit 1;
}
test -f "$SOURCE_ROOT/.project3_source.json" || { printf 'Pinned UniDepth source missing.\n'; exit 1; }
test -s "$CHECKPOINT_ROOT/model.safetensors" || { printf 'UniDepth checkpoint missing.\n'; exit 1; }
test -s "$CHECKPOINT_ROOT/config.json" || { printf 'UniDepth model config missing.\n'; exit 1; }

PROJECT3_LOG="$PROJECT3_ROOT/logs/setup_unidepth_$(date -u +%Y%m%dT%H%M%SZ).log"
mkdir -p "$PROJECT3_ROOT/logs" "$PROJECT3_ROOT/outputs"
exec > >(tee -a "$PROJECT3_LOG") 2>&1
printf 'Project: %s\nLog: %s\n' "$PROJECT3_ROOT" "$PROJECT3_LOG"
nvidia-smi

"$BASE_PYTHON" - "$PROJECT3_ROOT" <<'PY'
import sys
from pathlib import Path
import torch, torchvision
assert sys.version_info[:2] == (3, 10), sys.version
assert torch.__version__ == '2.5.1+cu121', torch.__version__
assert torchvision.__version__ == '0.20.1+cu121', torchvision.__version__
sys.path.insert(0, str(Path(sys.argv[1])/'scripts'))
from unidepth_assets import verify_bundle
verify_bundle(sys.argv[1])
PY

if [[ ! -x "$UNIDEPTH_ENV/bin/python" ]]; then
    "$BASE_PYTHON" -m venv --system-site-packages "$UNIDEPTH_ENV"
fi
"$UNIDEPTH_ENV/bin/python" -m pip install --disable-pip-version-check \
    -c "$PROJECT3_ROOT/constraints-unidepth-server.txt" \
    -r "$PROJECT3_ROOT/requirements-unidepth-runtime.txt"
# Use the verified source via sys.path; upstream package metadata includes
# training/demo extras that are unnecessary for this inference-only runtime.
"$UNIDEPTH_ENV/bin/python" -m pip check

"$UNIDEPTH_ENV/bin/python" - "$PROJECT3_ROOT" <<'PY'
from pathlib import Path
import json, subprocess, sys
import h5py, numpy, torch, torchvision
root = Path(sys.argv[1])
data = root/'data/nyu/nyu_depth_v2_labeled_redownload.mat'
assert torch.__version__ == '2.5.1+cu121', torch.__version__
assert torchvision.__version__ == '0.20.1+cu121', torchvision.__version__
assert Path(torch.__file__).resolve().is_relative_to(root/'envs/framewise'), torch.__file__
assert Path(numpy.__file__).resolve().is_relative_to(root/'envs/unidepth'), numpy.__file__
sys.path.insert(0, str(root/'scripts'))
from nyu_protocol import load_split
from unidepth_assets import NYU_SHA256
load_split(root/'data/nyu/splits.mat', 'dev')
with h5py.File(data, 'r') as source:
    if source['images'].shape != (1449,3,640,480) or source['depths'].shape != (1449,640,480):
        raise SystemExit('Unexpected NYU shapes')
info = {'python':sys.version, 'torch':torch.__version__, 'torch_file':torch.__file__,
                  'torchvision':torchvision.__version__, 'numpy':numpy.__version__,
                  'h5py':h5py.__version__, 'cuda_available':torch.cuda.is_available(),
                  'gpu':torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                  'nyu_data_sha256':NYU_SHA256}
print(json.dumps(info, indent=2))
if not torch.cuda.is_available(): raise SystemExit('CUDA unavailable')
(root/'logs/unidepth_environment.json').write_text(json.dumps(info,indent=2)+'\n')
(root/'logs/unidepth_pip_freeze.txt').write_text(subprocess.check_output(
    [sys.executable,'-m','pip','freeze'],text=True))
PY

export HF_HUB_OFFLINE=1
export WANDB_MODE=disabled
export MPLBACKEND=Agg
"$UNIDEPTH_ENV/bin/python" "$PROJECT3_ROOT/scripts/check_nyu_protocol.py"
"$UNIDEPTH_ENV/bin/python" "$PROJECT3_ROOT/scripts/unidepth_nyu_eval.py" \
    --split smoke --output "$PROJECT3_ROOT/outputs/unidepth_smoke_$(date -u +%Y%m%dT%H%M%SZ)"
printf 'UNIDEPTH_SMOKE_OK: One development image validated; full NYU evaluation not yet run.\n'
