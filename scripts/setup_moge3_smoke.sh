#!/usr/bin/env bash
set -euo pipefail

# Use a new installation directory on the Linux CUDA host.
runtime_dir=${1:?Provide a new runtime directory}
source_commit=74fbce054ebed49800de42d0ad0e83495065719a
model_revision=184008f877d7ad1ad4c2cd2182a9bd1f63d0e5be
model_sha=9b41b7b9f65ad80aab7ad686f5e9cc0d1fd33f1964022618dfbcd52fc1fb7925
python_spec=${MOGE3_PYTHON:-3.12}
checkpoint=${MOGE3_CHECKPOINT:-}
if [[ -n "$checkpoint" ]]; then
  checkpoint="$(realpath "$checkpoint")"
  printf '%s  %s\n' "$model_sha" "$checkpoint" | sha256sum -c -
fi
torch_spec="torch==2.9.1+cu128"
vision_spec="torchvision==0.24.1+cu128"

[[ "$(uname -s)" == Linux ]]
command -v uv
command -v nvidia-smi
nvidia-smi
mkdir "$runtime_dir"
cd "$runtime_dir"
git init source
git -C source fetch --depth 1 https://github.com/microsoft/MoGe.git "$source_commit"
git -C source checkout --detach "$source_commit"
uv venv --python "$python_spec" .venv
uv pip install --python .venv/bin/python --index https://download.pytorch.org/whl/cu128 \
  "$torch_spec" "$vision_spec"
printf '%s\n' "$torch_spec" "$vision_spec" > constraints-cu128.txt
uv pip install --python .venv/bin/python -c constraints-cu128.txt -e ./source h5py
uv pip check --python .venv/bin/python
if [[ -n "$checkpoint" ]]; then
  mkdir weights
  cp "$checkpoint" weights/model.pt
else
  .venv/bin/hf download Ruicheng/moge-3-vitl model.pt --revision "$model_revision" --local-dir weights
fi
printf '%s  weights/model.pt\n' "$model_sha" | sha256sum -c -
uv pip freeze --python .venv/bin/python > requirements-installed.txt
