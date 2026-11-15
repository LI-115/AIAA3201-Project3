# Part 2-B：Video Depth Anything 视频一致性

状态：**正式70帧/4窗口推理及服务器/本地产物审计PASS；同源并排与AI静态检查完成，已记录用户主观视频反馈**。本轮未开展NYU改进。可复核结果见 [证据索引](../../../results/part2b-video/README.md)。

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

独立 `envs/video` 不继承或移动 framewise/UniDepth 环境。验证包含macOS arm64 / CPU小尺寸，以及独立Linux Python3.12.16、Torch2.5.1+cu121 / torchvision0.20.1+cu121、CUDA12.1 / RTX A6000的默认518输入。上游 requirements 的旧 Torch/NumPy 版本未原样采用；使用明确的项目兼容配置。未安装 xFormers、decord、OpenEXR：采用官方 attention fallback、自有 OpenCV 解码，只保存 NPZ/MP4/PNG。无xFormers fallback的23帧smoke峰值allocated约7.83GiB、reserved11.64GiB；这不是正式70帧或上游性能复现。实际wheel版本及hash见 [Linux安装记录](../../../assets/vda/linux_cuda121_install.json)。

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

尾部追加末源帧副本，数量为 `(22 - N % 22) % 22 + 10`；返回结果截回 N。N=1 时补31帧、执行1窗口；N=23 时补31帧、执行2窗口。内部填充和重叠不是额外真实源帧，输出始终只有1/23帧，不能替代完整70帧正式运行。每次保存 `window_plan.json` 和实际 forward 的 BTCHW / autocast 记录。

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

runner 显式接收输入及预期 SHA，推理前严格校验源码和权重，输出目录必须不存在，失败留 `status.json`。只接受1/23/32帧，始终标 `smoke / course_clip=false`。旧smoke使用 `video_inputs.py`；2026-11-11新正式入口已实现同一持久PNG消费和严格校验，见 [统一命令](../video-comparison.md)，正式GPU分支已于2026-11-12通过，见下节正式证据。

## 已执行的 Linux / CUDA FP16 验证

用户在本机终端手动认证后成功复用SSH，并明确确认共享GPU已协调、允许两次短验证。未保存凭据。在独立的 `git archive cfcf8a1` 服务器快照准备环境；保持原framewise/UniDepth原位，不继承其site-packages。推理runner与CPU阶段同版，未重跑冻结基线。

新建conda-forge Python3.12.16前缀 `envs/video-python`，再建隔离 `envs/video`。CUDA12.1的PyTorch/torchvision Linux cp312 wheels从官方源取得并核对官方SHA；网络慢时本机下载后传输。12个匹配CUDA依赖缓存也逐一核对PyPI SHA并提供给pip；解析器仍从官方PyPI下载部分同版依赖。最终 `pip check`、47源码文件/权重、Linux CPU输入契约检查通过，CUDA可用。完整实际版本见GPU结果中的pip freeze。

通用setup不会自动强制cu121变体；复现本轮Linux验收时应先装已记录的cu121 wheels，再执行setup。本轮实际采用校验后的本地wheel加 `--find-links downloads --constraint requirements-video.txt`；若能直接访问官方wheel站，可使用以下**等价复现安装**（不是本轮实际网络下载路径）：

```bash
envs/video-python/bin/python -m venv envs/video
envs/video/bin/python -m pip install --constraint requirements-video.txt \
  torch==2.5.1+cu121 torchvision==0.20.1+cu121 \
  --index-url https://download.pytorch.org/whl/cu121
VIDEO_PYTHON="$PWD/envs/video-python/bin/python" bash scripts/setup_video_env.sh
```

以下推理和审计命令已实际执行，两个GPU进程**串行**，无warmup；输出目录已存在时应保留证据，不原地重跑：

```bash
envs/video/bin/python scripts/vda_smoke.py \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --expected-input-sha256 7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8 \
  --frames 1 --device cuda --input-size 518 --max-res 640 \
  --output outputs/vda_cuda_fp16_smoke1_20261110
# 同配置 --frames 23，输出 outputs/vda_cuda_fp16_smoke23_20261110
# 在服务器上对两个输出各执行（此例为23帧）：
envs/video/bin/python scripts/audit_vda_smoke.py \
  --output outputs/vda_cuda_fp16_smoke23_20261110 \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
```

两次实际BTCHW均为 `[1,32,3,518,924]`，窗口数1/2；autocast启用且dtype为float16，输入/参数仍float32。输出分别 `[1,360,640]` / `[23,360,640]`，float32且全部有限，MP4为1/23帧、24FPS。GPU峰值allocated为7.6270/7.8257GiB，reserved均11.640625GiB。仅存档冷启动整次infer耗时（约2.76/3.50s），包含预处理、窗口、拷贝和拼接，排除解码、模型加载与输出；不能据此比较稳态速度。前后快照均478MiB占用、0%利用率；其他用户常驻服务未改动，未建立独占。三张GPU预览0/11/22已查看。

## 跨平台解码差异与本地精确输入审计

源MP4 SHA一致，Linux服务器严格重解码审计PASS；Mac尝试对1帧输出做默认视频重解码审计时RGB hash不匹配。随后对23帧量化：两边都报告OpenCV4.12 / FFMPEG，但RGB最大通道差为5/255，约94.49%像素至少一个通道不同。此为实际平台解码差异观察，未进一步断言底层原因，详见 [逐帧对比](../../../results/part2b-video/decoder_comparison.json)。不把该失败改写成原视频本地审计PASS。

新增 `export_video_audit_frames.py`：在原Linux解码环境重解码，**仅当源RGB与缩放RGB均匹配本次推理manifest的字节hash时**保存无损PNG；PNG再读回与原数组严格相等。实际导出23对、46张PNG，无模型重推理。完整PNG传回本机后核对全部文件hash，再显式使用精确PNG模式审计1/23帧浮点和视频：

```bash
# 服务器CPU导出，必须在能够匹配原推理RGB字节的解码环境执行
envs/video/bin/python scripts/export_video_audit_frames.py \
  --run-output outputs/vda_cuda_fp16_smoke23_20261110 \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --destination outputs/vda_cuda_audit_inputs_20261110
# 完整产物/PNG安全传回后，本机CPU审计；1帧同理
envs/video/bin/python scripts/audit_vda_smoke.py \
  --output outputs/vda_cuda_fp16_smoke23_20261110 \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --decoded-input outputs/vda_cuda_audit_inputs_20261110
```

本地精确PNG模式PASS：源视频文件SHA、全部原始/缩放RGB字节hash、预测文件hash/float32/有限性/索引/FPS和MP4计数均匹配。该模式必须明确指定，不会从视频解码失败静默降级，不宣称Mac重新解码逐字节一致；仍未独立重推理或评价质量。CPU契约测试覆盖无损导出和单像素篡改拒绝。完整PNG/NPZ/MP4均留忽略outputs，只入库小型元数据与预览。

该导出仍是旧smoke的事后审计工具。2026-11-11新增 `shared_video_frames.py` 与 `course_video_infer.py`，正式70帧已先生成相同PNG，新入口直接消费并强制逐张hash；两方法CPU资产/输入预检PASS，2026-11-12正式GPU推理及双端审计已通过，T02不重跑。

## 正式70帧：老师澄清后解除素材数量阻塞

2026-11-11用户转述老师：“超过100用100，不足取全部”，即前 `min(真实源帧数,100)`；当前指定过山车用全部70帧。[规则来源](../../../assets/video/course_protocol_20261111.json)是用户转述而非独立教师原文。原 [70帧核查](../../../reports/VIDEO_100_FRAME_CHECK.md)事实仍成立，不重复、插值、拼接或静默换片，不将旧smoke/pilot事后改为正式结果。

新共享输入/正式入口和命令见 [video-comparison.md](../video-comparison.md)，[70帧准备证据](../../../results/video-inputs/README.md)已归档。两模型直接读相同PNG，强制manifest/逐图hash与固定模型资产；使用新输出目录。VDA70帧按官方时间机制运行4窗口，尾部内部填充28帧，返回70张真实输出，不计内部重复为新源帧。

2026-11-12按用户要求等待GPU稳定空闲后完成VDA70帧，4次实际forward `[1,32,3,518,924]`、FP16 autocast / FP32参数，尾部28内部填充，返回 `[70,360,640]` 有限float32。高层API同步耗时6.567882s，约93.827ms/真实帧摊销，峰值allocated/reserved7.825791/11.699219GiB；一次首帧窗口预热。完整浮点已下载，服务器/本地审计完全一致。[正式summary](../../../results/part2b-video/formal70_20261112/summary.json)、[同源比较](../../../results/video-comparison70/README.md)。加载时出现其他新进程，非独占；DAV2 FP32/VDA FP16及环境差异不支持严格速度排名。没有GT或光流指标，未证明整体稳定性优胜。

三列视频70帧/24FPS与14张联系表已生成，AI查看全部静态帧和9张完整图；原summary视觉验收false保留，2026-11-15用户主观观感已追加，报告图注/成稿待。已记录局部外观变化和细节/显示局限，不把候选局限冒充GT证实的距离错误。

## 验收

- [x] 固定官方版本、47文件哈希、权重revision/字节数/hash并实际下载校验。
- [x] 独立本地环境、CPU小尺寸1/23真实帧、官方单/双窗口、浮点及视频审计。
- [x] Linux独立环境、CUDA FP16 / 518输入的单/双窗口、服务器原视频与本地精确PNG审计。
- [x] 用户转述老师的min(N,100)说明及70个真实源帧；共享PNG与严格入口CPU预检。
- [x] DAV2/VDA同源70PNG、正式预测/视频/性能记录及双端产物审计。
- [x] 同步并排与全部静态联系表检查、局部外观/局限案例记录。
- [x] 一名用户的主观视频观感已独立归档。
- [ ] 报告结果段落与案例图注整理。

建议负责人 A，B 复核；仍只是建议，不绑定到成员。本轮文件责任与验证记录见 [CPU阶段日志](../../../worklogs/2026-11-10-vda-preparation.md) 和 [CUDA阶段日志](../../../worklogs/2026-11-10-vda-cuda-validation.md)。

2026-11-15[用户视频反馈](../../../results/video-comparison70/human_review_20261115.json)：DAV2闪烁比VDA频繁，重叠物体处尤明显；VDA变化更平稳；远处树木可辨但不清晰。限于本片段主观观察，用户未给精确帧号，树木问题未明确归属某方法，无量化稳定性或GT精度结论。原始预测/summary与早先AI静态记录保持原样。
