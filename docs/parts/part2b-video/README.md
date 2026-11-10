# Part 2-B：Video Depth Anything 视频一致性

状态：**固定资产、独立环境及 CPU 小尺寸 smoke 已验收；服务器与正式 100 帧未完成**。本轮只推进 T02 的本地阶段，未同时开展 NYU 改进。可复核结果见 [证据索引](../../../results/part2b-video/README.md)。

## 固定版本与环境

使用官方 **relative / Small / offline** 模型，未改为单帧独立视频推理。源码与权重均已实际下载并核验，详见 [47 文件及权重清单](../../../assets/vda/manifest.json)。

| 项目 | 固定值 |
|---|---|
| 官方源码 | [Video-Depth-Anything](https://github.com/DepthAnything/Video-Depth-Anything/tree/4f5ae23172ba60fd7bc11ef671cca678842c7072) |
| commit | `4f5ae23172ba60fd7bc11ef671cca678842c7072`（此次核查后用于推理固定，不再只是素材追踪） |
| 源归档 SHA-256 | `c6b168840ef9c3bea586eb60cda474d01b840843cc68dee58eee36e11ab6c087` |
| 官方权重 | [Video-Depth-Anything-Small](https://huggingface.co/depth-anything/Video-Depth-Anything-Small/tree/256875362cff76724b920335dfb4b29dd611f66e)；relative，非 metric |
| HF revision | `256875362cff76724b920335dfb4b29dd611f66e` |
| 文件 / 字节数 | `video_depth_anything_vits.pth` / 116,440,756 |
| 权重 SHA-256 | `13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609` |
| 源码 / Small 权重许可证 | Apache-2.0；捆绑组件保留各文件通知 |
| 项目兼容环境 | Python 3.12、Torch 2.5.1、torchvision 0.20.1、NumPy 2.2.6；[requirements](../../../requirements-video.txt) |

独立 `envs/video` 不继承或移动 framewise/UniDepth 环境。本轮验证平台为 macOS arm64 / CPU；Linux、CUDA FP16、默认 input_size518 未验证。上游 requirements 的旧 Torch/NumPy 版本未原样采用；使用明确的项目兼容配置。未安装 xFormers、decord、OpenEXR：采用官方 attention fallback、自有 OpenCV 解码，只保存 NPZ/MP4/PNG。GPU fallback 的显存开销需实测；本轮不声称复现上游速度或显存。

```bash
# 新建独立环境并准备固定资产；已存在但不匹配的资产会被拒绝，不覆盖
VIDEO_PYTHON=python3.12 bash scripts/setup_video_env.sh
# 仅准备/核验资产也可使用 stdlib Python + curl
python3 scripts/vda_assets.py
python3 scripts/vda_assets.py --verify-only
```

本机初次 pip 因证书链失败，实际以 `PIP_CERT=/etc/ssl/cert.pem` 指向系统 CA 后成功；这是本机设置，不要照搬到其他系统，不关闭 TLS 验证。源码、权重、环境和完整输出均忽略，不进 Git。

## 官方时间机制与真实源帧

固定 [video_depth.py](https://github.com/DepthAnything/Video-Depth-Anything/blob/4f5ae23172ba60fd7bc11ef671cca678842c7072/video_depth_anything/video_depth.py)：`INFER_LEN=32`，`OVERLAP=10`，步长22，`KEYFRAMES=[0,12,24,25,26,27,28,29,30,31]`，`INTERP_LEN=8`。下一个窗口前10位置复用上一个窗口的 keyframes；相对深度用2个锚帧拟合窗口间 scale/shift，再在8个重叠预测上混合。这是预测之间的官方拼接，不使用 GT。

尾部追加末源帧副本，数量为 `(22 - N % 22) % 22 + 10`；返回结果截回 N。N=1 时补31帧、执行1窗口；N=23 时补31帧、执行2窗口。内部填充和重叠不是额外真实源帧，输出始终只有1/23帧，不能用于满足课程100帧。每次保存 `window_plan.json` 和实际 forward 的 BTCHW / autocast 记录。

## 已执行的 CPU 最小验证

以下命令已实际执行（Python 3.12，FP32，4 CPU线程）；故意使用小尺寸验证入口与时间路径，不能用于正式质量或性能结论：

```bash
envs/video/bin/python scripts/vda_smoke.py \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --expected-input-sha256 7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8 \
  --frames 23 --device cpu --fp32 --input-size 98 --max-res 224 \
  --output outputs/vda_smoke_cpu23_20261110_final
# 同样命令改 --frames 1，输出为 outputs/vda_smoke_cpu1_20261110_final

envs/video/bin/python scripts/audit_vda_smoke.py \
  --output outputs/vda_smoke_cpu23_20261110_final \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
envs/video/bin/python scripts/check_video_contract.py
```

实际张量 `[1,32,3,98,168]`，输出分别 `[1,126,224]` / `[23,126,224]`，float32 且全部有限。独立重开 NPZ、从源视频重新解码并逐帧复核 RGB hash、顺序、维度和 MP4 帧数/FPS（24）。已查看中间帧预览；未做质量验收或稳定性结论。CPU一帧与23帧最终 smoke 同时运行，冷启动时间仅存档，不做性能比较。

runner 显式接收输入及预期 SHA，推理前严格校验源码和权重，输出目录必须不存在，失败留 `status.json`。只接受1/23/32帧，始终标 `smoke / course_clip=false`。目前的 `video_inputs.py` 提供真实源RGB及缩放后RGB字节hash，尚不是两模型已消费的共享持久帧清单。

## 下一步：实际可用的服务器 GPU

本轮 BatchMode SSH 被拒绝，未取得 GPU 会话或核查占用；不记录凭据。先实际登录、确认 Python3.12 可用并协调 GPU，再在独立协作 checkout 安装，不覆盖原实验目录。以下是**尚未执行**的验收命令：

```bash
VIDEO_PYTHON=python3.12 bash scripts/setup_video_env.sh
nvidia-smi
# 协调GPU后；新输出目录，默认 CUDA FP16 / input_size518 / max_res640
envs/video/bin/python scripts/vda_smoke.py \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --expected-input-sha256 7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8 \
  --frames 1 --output outputs/vda_cuda_fp16_smoke1
# 再用 --frames 23 和新的输出目录验证第二窗口；对两个输出各跑 audit_vda_smoke.py
```

记录实际 CUDA环境、tensor、精度、峰值 allocated/reserved 和 GPU 占用快照。smoke 无 warmup，时间包含官方整次 infer_video_depth 的预处理、窗口、拷贝和拼接，排除解码、模型加载及输出，不作为正式 benchmark。显存不足应记录失败和配置，不改冻结基线。

## 正式 100 帧及公平比较

[素材核查](../../../reports/VIDEO_100_FRAME_CHECK.md) 仍成立：指定过山车只有70帧。正式任务等待新指定素材或明确替代许可及来源记录，不重复、插值、跨场景拼接或静默换片。`vda_smoke.py` 不能跑100帧；素材锁定后另建正式入口，并给 DAV2 新入口增加显式输入与强制权重/源hash，保留冻结脚本。

两模型须消费同一批100个真实RGB帧和顺序/FPS，保存持久frame manifest、原始浮点输出、status、配置、环境、同步计时/暖机和并发记录。当前仅有VDA smoke，其manifest不等于完成双模型对照。后续预先固定整段色标映射及极性，不逐帧归一化，不用GT对齐；无视频GT不编造RMSE。DAV2为FP32，VDA拟用FP16，精度差异和不同计时范围必须披露。

## 验收

- [x] 固定官方版本、47文件哈希、权重revision/字节数/hash并实际下载校验。
- [x] 独立本地环境、CPU小尺寸1/23真实帧、官方单/双窗口、浮点及视频审计。
- [ ] Linux环境、实际CUDA FP16 / 518输入的单/双窗口验收。
- [ ] 素材说明/批准与100个真实源帧可核验。
- [ ] DAV2/VDA共享持久输入、正式预测/视频/性能与正常及失败案例。

建议负责人 A，B 复核；仍只是建议，不绑定到成员。本轮文件责任与验证记录见 [session log](../../../worklogs/2026-11-10-vda-preparation.md)。
