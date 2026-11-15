# 环境、目录与迁移

所有命令在本仓库根目录执行。新的 Git 仓库用于共享代码与小型证据；原实验目录仍保存完整数据、模型、环境和预测，两者不能混为一谈。

## 第一次加入

```bash
git clone https://github.com/LI-115/AIAA3201-Project3.git
cd AIAA3201-Project3
git switch -c chore/local-setup
```

仓库为私有，队友需先获得仓库访问权限并完成 GitHub 身份验证。使用 GitHub CLI 时可用 `gh repo clone LI-115/AIAA3201-Project3`。先读 [状态](../../STATUS.md)、[数据说明](../data/README.md) 和自己负责部分的 README。

在本机创建被忽略的 `LOCAL_CONTEXT.md`，记录自己的数据位置、服务器连接方式、可用环境和输出位置；不要填写密码或令牌。账号和主机信息由两人私下共享，仓库不携带它们。

## CPU 检查环境

Python 3.12、约几百 MB 磁盘；不需要 Torch、CUDA 或数据全集：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-checks.txt
.venv/bin/python scripts/check_stereo_protocol.py
.venv/bin/python scripts/check_nyu_protocol.py
.venv/bin/python scripts/check_framewise_io.py
.venv/bin/python scripts/check_video_contract.py
.venv/bin/python scripts/check_shared_video_frames.py
.venv/bin/python scripts/verify_repository.py
```

Middlebury 正式推理只需 `requirements-stereo.txt`；完整 CPU 检查还需要 h5py/scipy/imageio。此环境的 NumPy 2.2.6 与 DAV2 的 NumPy 1.26.4 分开，不把不同 requirements 文件全部装进一个环境。

## 已有服务器：优先复用，不重新安装

原服务器已验证：RTX A6000 48 GiB、Python 3.10.22、Torch 2.5.1+cu121、torchvision 0.20.1+cu121。驱动显示 CUDA 12.8 是驱动支持版本，不代表必须安装 cu128。系统 Python 3.14 不用于这些模型。

最稳妥的做法是保持原项目位置，使用其解释器执行新仓库中的脚本。脚本会从自身所在目录计算数据和源码根目录，所以先在新仓库通过下节恢复资产，再链接数据；不复制或移动 venv。以下命令的 `PROJECT3_LEGACY` 自行设为原项目的绝对路径：

```bash
export PROJECT3_LEGACY=/absolute/path/to/existing/project
python3 scripts/prepare_unidepth_assets.py --local-project "$PROJECT3_LEGACY"
mkdir -p data/nyu
ln -s "$PROJECT3_LEGACY/data/nyu/nyu_depth_v2_labeled_redownload.mat" data/nyu/nyu_depth_v2_labeled_redownload.mat
ln -s "$PROJECT3_LEGACY/data/nyu/splits.mat" data/nyu/splits.mat
"$PROJECT3_LEGACY/envs/unidepth/bin/python" scripts/unidepth_assets.py --root .
```

仅在目标链接不存在时执行 `ln -s`；若已有文件，先核验再复用。UniDepth 环境通过 `--system-site-packages` 继承原 `envs/framewise` 的 Torch；父环境必须留在原位置。上述方式可直接用于后续只读审计，通常无需重跑冻结基线。

DAV2 使用原解释器时，还需在新根目录准备对应 `third_party/Depth-Anything-V2`、`checkpoints/depth_anything_v2_vits.pth` 和视频；可在不存在的目标位置建立指向原资产的链接，或使用下一节安装流程。不得把服务器环境覆盖成 Mac 环境。

## 全新 Linux / NVIDIA 环境

需要 git、curl、nvidia-smi、Conda、可访问官方源。先按 [数据文档](../data/README.md) 获取 NYU，以下脚本会使用网络下载官方代码/权重。Conda 位置可通过 `PROJECT3_CONDA` 指定。

```bash
export PROJECT3_CONDA=/opt/miniconda3/bin/conda
bash scripts/setup_framewise_server.sh
bash scripts/run_stage1b_server.sh --smoke-only
python3 scripts/prepare_unidepth_assets.py
bash scripts/setup_unidepth_server.sh
```

最后一个脚本需要已上传正确 NYU 文件。`prepare_unidepth_assets.py` 将被忽略的固定源码、权重、兼容原安装器的 bundle 清单准备好，无需旧离线压缩包；使用 curl 下载、逐文件校验哈希，遇到已有但不一致的文件会停止，不覆盖。若服务器无法访问 Hugging Face，可在可联网机器准备后传输这两个资产目录及隐藏清单，或从已有原项目按 `--local-project` 导入。不是更换模型或信任损坏文件的理由。

Git 中的固定元数据及导入流程已可 CPU 检查；全新 Linux 安装未在此次仓库整理中重新执行。实际已完成的 GPU 实验来自原服务器，见 [证据](../../results/README.md)。

VDA现有独立入口 `VIDEO_PYTHON=python3.12 bash scripts/setup_video_env.sh`，使用 [requirements-video.txt](../../requirements-video.txt)，不继承framewise/UniDepth环境；不匹配资产停止，不覆盖。本地macOS/CPU及独立Linux CUDA12.1环境已实际验证；CUDA FP16 / 518的1/23帧smoke通过，详见 [Part 2-B](../parts/part2b-video/README.md)。本轮另建conda-forge Python3.12.16前缀与隔离venv，Torch2.5.1+cu121 / torchvision0.20.1+cu121；实际wheel版本/hash见 [Linux安装记录](../../assets/vda/linux_cuda121_install.json)。原Python3.10环境原位保留，不继承其site-packages。GPU协调由用户明确确认，仍未建立独占。

## 共享 GPU 与输出

- 两人开跑前查看 `nvidia-smi`，在工作记录中记开始/结束、显存、并发情况。不得停止另一人的进程。
- 各自使用独立分支和输出目录，如 `outputs/<method>_<split>_<UTC时间>/`，不覆盖基线。
- 正式性能比较用同一设备、输入和计时范围；建议串行测量。峰值 allocated/reserved 和 nvidia-smi 整卡占用含义不同。
- 传输完成后验证大小和哈希，尤其 NYU 浮点预测；不要审计还在写入的文件。

回到 [项目入口](../../README.md)。

2026-11-12两模型正式70帧及双端审计已通过；[统一入口](../parts/video-comparison.md)保留复现命令，不默认重跑。2026-11-15用户重新认证后实查home旧路径已链接到第二数据盘，原项目存在；保持该别名与framewise/UniDepth原位依赖。


## 存储与备份（2026-11-15）

[保全证据](../../results/preservation/20261115/README.md)记录已有本地大文件、补传小文件、环境清单和实际空间。只读工具 `audit_local_preservation.py` 生成全文件SHA清单并与冻结记录比对；传入本机实际原实验根、NYU数据和splits路径，输出须为新文件。完整清单/新备份目录见忽略LOCAL_CONTEXT。

服务器共享课程数据根使用忽略LOCAL_CONTEXT中的 `PROJECT3_SHARED_ROOT`，只读。当前project3_depth的NYU/splits/指定视频和checkpoints下三模型均已SHA匹配。后续可以配置共享路径或明确链接，不能先删自己的文件再假定共享副本相同。本轮没有替换数据引用；完整70PNG仍用冻结清单，不在新平台重新解码替代。

缓存/下载包可以重建，但依赖freeze不是完整环境备份，venv不能直接搬到Mac运行。清理前先确定活动安装/编辑会话与父环境依赖，保留可复核结果和原始预测。不执行全home、全tmp或其他用户目录的无差别删除。
