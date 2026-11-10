#!/usr/bin/env bash
# Run in a new project directory on the user's Linux NVIDIA server.
set -euo pipefail
PROJECT3_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT3_ENV="$PROJECT3_ROOT/envs/framewise"
PROJECT3_CONDA="${PROJECT3_CONDA:-/opt/miniconda3/bin/conda}"

for dependency in git curl nvidia-smi; do
    command -v "$dependency" >/dev/null || { printf 'Missing command: %s\n' "$dependency"; exit 1; }
done
test -x "$PROJECT3_CONDA" || { printf 'Conda not found: %s\n' "$PROJECT3_CONDA"; exit 1; }
mkdir -p "$PROJECT3_ROOT"/{envs,third_party,checkpoints,data/video,outputs,logs}
PROJECT3_LOG="$PROJECT3_ROOT/logs/setup_framewise_$(date -u +%Y%m%dT%H%M%SZ).log"
exec > >(tee -a "$PROJECT3_LOG") 2>&1
printf 'Project directory: %s\nSetup log: %s\n' "$PROJECT3_ROOT" "$PROJECT3_LOG"
nvidia-smi

if [[ ! -x "$PROJECT3_ENV/bin/python" ]]; then
    # Use conda-forge explicitly; no changes to the shared base environment or shell init.
    "$PROJECT3_CONDA" create --yes --prefix "$PROJECT3_ENV" --override-channels -c conda-forge python=3.10 pip
fi
"$PROJECT3_ENV/bin/python" -c 'import sys; assert sys.version_info[:2] == (3, 10), sys.version'
if "$PROJECT3_ENV/bin/python" - "$PROJECT3_ROOT/requirements-framewise.txt" <<'PY'
from importlib.metadata import version, PackageNotFoundError
import sys
required = {'torch':'2.5.1+cu121','torchvision':'0.20.1+cu121'}
for line in open(sys.argv[1]):
    line = line.split('#')[0].strip()
    if line:
        name, value = line.split('==')
        required[name] = value
try:
    matched = all(version(name) == value for name, value in required.items())
except PackageNotFoundError:
    matched = False
sys.exit(0 if matched else 1)
PY
then
    printf 'Existing dependency versions match; reusing the installed environment.\n'
else
    "$PROJECT3_ENV/bin/python" -m pip install --disable-pip-version-check \
        torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu121
    "$PROJECT3_ENV/bin/python" -m pip install --disable-pip-version-check -r "$PROJECT3_ROOT/requirements-framewise.txt"
fi
"$PROJECT3_ENV/bin/python" -m pip check

"$PROJECT3_ENV/bin/python" "$PROJECT3_ROOT/scripts/upstream_source.py" --root "$PROJECT3_ROOT"

download_once() {
    local project3_url="$1" project3_destination="$2"
    if [[ ! -s "$project3_destination" ]]; then
        for project3_attempt in 1 2 3; do
            if curl --fail --location --http1.1 --connect-timeout 30 --max-time 1800 \
                --output "$project3_destination.partial" "$project3_url"; then
                mv "$project3_destination.partial" "$project3_destination"
                return 0
            fi
            printf 'Download attempt %s/3 failed: %s\n' "$project3_attempt" "$project3_url"
        done
        return 1
    fi
}
download_once \
    'https://huggingface.co/depth-anything/Depth-Anything-V2-Small/resolve/main/depth_anything_v2_vits.pth?download=true' \
    "$PROJECT3_ROOT/checkpoints/depth_anything_v2_vits.pth"
download_once \
    'https://raw.githubusercontent.com/DepthAnything/Video-Depth-Anything/4f5ae23172ba60fd7bc11ef671cca678842c7072/assets/example_videos/davis_rollercoaster.mp4' \
    "$PROJECT3_ROOT/data/video/davis_rollercoaster.mp4"

"$PROJECT3_ENV/bin/python" - "$PROJECT3_ROOT" <<'PY'
from pathlib import Path
import hashlib, json, platform, subprocess, sys
import cv2
import torch
import torchvision
root = Path(sys.argv[1])
sys.path.insert(0,str(root/'scripts'))
from upstream_source import describe_source
source = describe_source(root/'third_party/Depth-Anything-V2')
if not torch.cuda.is_available():
    raise SystemExit('CUDA unavailable. Stop here; do not silently run the experiment on CPU.')
weights = root / 'checkpoints/depth_anything_v2_vits.pth'
state = torch.load(weights, map_location='cpu', weights_only=True)
if not isinstance(state, dict) or not state:
    raise SystemExit('Checkpoint is not a nonempty state dictionary')
video = root / 'data/video/davis_rollercoaster.mp4'
cap = cv2.VideoCapture(str(video))
count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps = cap.get(cv2.CAP_PROP_FPS)
readable, first = cap.read()
cap.release()
if not readable or count < 1 or fps <= 0:
    raise SystemExit('Required video failed validation')
info = {'python': sys.version, 'platform': platform.platform(),
        'torch': torch.__version__, 'torchvision': torchvision.__version__,
        'torch_cuda_runtime': torch.version.cuda, 'gpu': torch.cuda.get_device_name(0),
        'gpu_total_bytes': torch.cuda.get_device_properties(0).total_memory,
        'source_video_frames': count, 'source_video_fps': fps,
        'course_100_frames_available': count >= 100,
        'source_video_hw': list(first.shape[:2]),
        'assets_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in [weights, video]},
        'upstream_commit': source['commit'],
        'upstream_source': source,
        'attention_backend': 'official PyTorch fallback; optional xformers not installed'}
(root/'logs/framewise_environment.json').write_text(json.dumps(info,indent=2)+'\n')
(root/'logs/framewise_pip_freeze.txt').write_text(subprocess.check_output([sys.executable,'-m','pip','freeze'],text=True))
print(json.dumps(info,indent=2))
if count < 100:
    print(f'COURSE_CLIP_SHORT: official asset has {count} frames; course requires 100. '
          'Use a one-frame smoke test; resolve the asset mismatch before the formal 100-frame run.')
print('SETUP_OK: Environment and assets ready for the one-frame smoke test.')
PY
