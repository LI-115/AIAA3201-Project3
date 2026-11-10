# 2026-11-10 · T02 VDA服务器CUDA验证

- 执行者 / GitHub账号：Codex辅助执行，用户LI-115完成本机SSH认证；具体贡献待人工复核，不绑定A/B。
- AI辅助工具与人工复核：Codex本地终端、已认证SSH复用、服务器命令及产物读取；人工方法复核待完成。
- 任务ID / 分支 / commit：T02 / feat/vda-preparation；起点cfcf8a1；本记录首次写入时尚未提交。
- 工作开始/结束与时区：2026-11-10约23:12起，Asia/Shanghai；GPU推理为23:28:10–23:28:30；其后完成传输、本地精确输入审计及收尾，精确时间见summary和Git记录。

## 目标和改动

续接本地1/23帧CPU阶段，完成实际Linux独立环境及默认518输入的CUDA FP16单/双窗口验证，不开展其他改进。用户在本机终端认证后已成功复用SSH连接。开始前git fetch并检查工作区干净，分支仍为feat/vda-preparation，草稿PR #1开放。服务器使用git archive cfcf8a1导出的独立快照，不是git clone；完整路径、连接socket仅见忽略LOCAL_CONTEXT，未复制凭据。原服务器实验目录及framewise/UniDepth环境保持原位置。

## 输入与关键命令

服务器实查为RTX A6000，49140MiB总显存，开始快照约478MiB已占用、0%利用率；另一个用户的常驻服务约470MiB，未终止或改动。用户明确回答“已协调，可以运行短验证”；独占状态未建立。已串行运行两次smoke，记录同期状态，不用冷启动耗时做性能对比。

已有服务器framewise解释器只读查询为Torch2.5.1+cu121 / torchvision0.20.1+cu121，保留原环境。系统base为Python3.14，新建独立conda-forge Python3.12.16前缀envs/video-python，再创建不继承site-packages的envs/video。磁盘初始约18GiB可用，安装中持续观察。

固定源码/权重清单沿用assets/vda/manifest.json；本地已验证源归档和Small权重上传到新目录，再由服务器准备器严格核验。源码、runner、输入协议与本地CPU阶段保持同版。

服务器直下PyTorch wheel速度较低；只停止我们自己新建的VDA pip下载进程，改为从官方源本地下载Linux cp312 CUDA12.1 wheels、核对官方index给出的SHA后传输。未终止其他用户或原实验进程。PyTorch wheel预期SHA为222be02548c2e74a21a8fbc8e5b8d2eef9f9faee865d70385d2eb1b9aabcbc76。随后切换到官方PyPI并提供find-links缓存，部分依赖实际仍从PyPI下载；安装通过。缓存与主wheel的核验范围见assets/vda/linux_cuda121_install.json，不声称做了全部安装后文件hash审计。

## 实际安装、推理和审计命令

下面为新快照目录中的实际核心命令；SSH/scp连接前缀与机器绝对路径仅见LOCAL_CONTEXT。网络慢的前两次pip下载只终止我们自己的新VDA进程，均保留日志；没有终止其他用户或旧环境进程。

```bash
/opt/miniconda3/bin/conda create --prefix envs/video-python \
  --override-channels -c conda-forge python=3.12 pip --yes --no-default-packages
envs/video-python/bin/python -m venv envs/video
# 官方Linux cp312 wheels已在本机核对SHA，传输后服务器再次sha256sum
PIP_INDEX_URL=https://pypi.org/simple envs/video/bin/python -m pip install \
  --find-links downloads --constraint requirements-video.txt \
  downloads/torch-2.5.1+cu121-cp312-cp312-linux_x86_64.whl \
  downloads/torchvision-0.20.1+cu121-cp312-cp312-linux_x86_64.whl
PIP_INDEX_URL=https://pypi.org/simple \
  VIDEO_PYTHON="$PWD/envs/video-python/bin/python" bash scripts/setup_video_env.sh
envs/video/bin/python scripts/check_video_contract.py

envs/video/bin/python scripts/vda_smoke.py \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --expected-input-sha256 7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8 \
  --frames 1 --device cuda --input-size 518 --max-res 640 \
  --output outputs/vda_cuda_fp16_smoke1_20261110
# 同参数 --frames 23，新输出 outputs/vda_cuda_fp16_smoke23_20261110；串行执行

envs/video/bin/python scripts/audit_vda_smoke.py \
  --output outputs/vda_cuda_fp16_smoke23_20261110 \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
# 服务器上1帧也已执行同类审计，两个均PASS
```

GPU运行结束后，新增CPU-only导出helper上传至该快照，先核对原推理manifest，再保存无损PNG；模型runner与源/权重未改，未重跑GPU：

```bash
envs/video/bin/python scripts/export_video_audit_frames.py \
  --run-output outputs/vda_cuda_fp16_smoke23_20261110 \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --destination outputs/vda_cuda_audit_inputs_20261110
# 全部输出与46PNG传回Mac后，本地显式审计；1帧同样已通过
envs/video/bin/python scripts/audit_vda_smoke.py \
  --output outputs/vda_cuda_fp16_smoke23_20261110 \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --decoded-input outputs/vda_cuda_audit_inputs_20261110
```

## 证据与核验

- [GPU结果索引](../results/part2b-video/README.md)、[1帧summary](../results/part2b-video/cuda_fp16_1/summary.json)、[23帧summary](../results/part2b-video/cuda_fp16_23/summary.json)。实际输入BTCHW `[1,32,3,518,924]`，1/2窗口，FP16 autocast已启用、输入/参数float32。输出 `[1,360,640]` / `[23,360,640]` float32全部有限，MP4为1/23帧、24FPS。官方内部padding各31帧不计源帧，不声称完成100帧。
- GPU峰值allocated为7.627046/7.825684GiB，reserved均11.640625GiB，是本进程PyTorch分配器记录，不是整卡独占用量。冷启动整次infer约2.7569/3.5044s，无warmup；包含预处理、窗口、拷贝、拼接，排除解码、模型加载及输出，不能作稳态性能比较。
- [协调/资源快照](../results/part2b-video/gpu_resource_context.json)：明确用户确认后串行运行，前后478MiB/0%，其他常驻服务未改动，未证明全程独占。运行后我们的GPU进程均退出。剩余磁盘约8GiB；模型/输出不进入Git，后续运行前再次核查。
- 服务器原环境严格重解码审计 [1帧PASS](../results/part2b-video/cuda_fp16_1/audit_server.json) / [23帧PASS](../results/part2b-video/cuda_fp16_23/audit_server.json)。完整NPZ/MP4已传回；本地独立重开，核对预测文件SHA、float32/shape/有限性、索引/FPS/色标范围和视频计数。
- **实际失败及修复范围**：Mac首次对1帧输出执行默认视频重解码审计，源RGB hash断言失败，未继续将该模式标PASS。相同MP4 SHA、双方OpenCV4.12/FFMPEG仍存在跨平台RGB差异；独立逐帧对比23帧，最大通道差5/255，约94.49%像素至少一通道不同；[量化记录](../results/part2b-video/decoder_comparison.json)。未断言底层具体原因，未改源视频或放宽hash。
- 原Linux环境重新解码并导出23对源/缩放RGB，全部匹配**原推理manifest**的字节hash；PNG读回严格相等。[46文件hash清单](../results/part2b-video/exact_input_export.json)。完整PNG传回Mac，文件hash和像素hash均复核通过，显式 `--decoded-input` 模式完成 [1帧PASS](../results/part2b-video/cuda_fp16_1/audit_local_exact_png.json) / [23帧PASS](../results/part2b-video/cuda_fp16_23/audit_local_exact_png.json)。该模式保留视频文件SHA校验，不宣称Mac原视频逐字节解码一致，不独立重推理或评价质量。
- 三张GPU预览0/11/22均已查看，RGB与相对深度可辨识；没有视频GT，不编造RMSE或时间稳定性定量结论。[GPU归档转换](../results/part2b-video/gpu_archive_provenance.json)仅将pip freeze中的torch/torchvision机器本地wheel URL转为已核实同版pin；保留原/转换hash，其余元数据按字节复制。完整预测、PNG、MP4、原GPU快照、安装日志均留忽略目录。
- GPU runner、video_inputs、vda_assets和requirements的SHA与本地当前文件一致。14冻结脚本及46历史证据未改。旧CPU 1/23帧使用更新后审计器复核，结果与原归档逐字段相等。
- `check_video_contract.py`新增无损导出/篡改拒绝与GPU小型归档检查，PASS；Python编译、diff检查、仓库链接/hash/范围检查PASS。只读取小型历史表格，不重算NYU/Middlebury。

## 结论、限制与下一步

本轮代码改动为 `scripts/audit_vda_smoke.py`（显式精确PNG模式及计数核验）、新增 `scripts/export_video_audit_frames.py`、`scripts/check_video_contract.py`（回归/归档检查）；未修改模型推理runner、输入协议、权重或冻结14脚本。新增Linux安装元数据、CUDA小型证据及解码差异；更新相关README、STATUS、AI_HANDOFF、提示词、WORKLOG和日志索引。任务结束后不保留独占文件认领。

**T02已验收完成**；Part2-B正式100帧仍未完成。下一位先处理T01素材/明确替代许可及来源；另建正式共享持久PNG清单与DAV2严格新入口，让两模型读取同一份实际RGB，保留冻结DAV2。当前导出helper只是事后审计，不代表新runner已消费PNG。无需重复本轮GPU smoke，也不移动VDA/UniDepth/framewise环境。完整实际服务器路径与连接条件见LOCAL_CONTEXT；SSH复用不视作永久授权会话。

本轮未开展T04/T05、应用或报告，未使用test654选方法/调参，未重新跑已完成基线。最终提交与远端CI在收尾后追加，人工方法与证据复核仍待完成。

## 收尾检查

- 本地 `scripts/check_video_contract.py`、Python编译与diff检查PASS；无损PNG单像素篡改被拒绝。更新后默认视频审计对早先CPU 1/23帧结果与原归档逐字段相等；新增PNG模式只在显式指定时启用。
- `python3 scripts/verify_repository.py`：175候选文件、223本地链接、14冻结脚本与46历史证据hash一致；精简Stereo/NYU表格一致，未读完整NYU数据/预测。GPU实际runner/输入/资产工具/requirements hash与当前代码相同。
- 草稿PR #1沿用本分支更新，远端CI结果在完成后补记；不合并、不改仓库可见性。

## 发布与远端验收

- 实现与证据commit `970d52d712360c69a195702ec2d62a3ee2acac1b` 已推送至feat/vda-preparation；[草稿PR #1](https://github.com/LI-115/AIAA3201-Project3/pull/1)标题/说明已按最终Linux/CUDA与精确输入审计范围更新，未合并。
- 该实现的 [push CI](https://github.com/LI-115/AIAA3201-Project3/actions/runs/42847179619) 与 [PR CI](https://github.com/LI-115/AIAA3201-Project3/actions/runs/42847194445)均SUCCESS。Ubuntu/Python3.12重新安装CPU检查依赖后，stereo/NYU/framewise/video契约和仓库核验逐项通过；远端CI没有运行GPU模型。GPU证据来自本轮直接SSH执行和检查的产物，不是用户返回日志。
- 发布后工作区干净、分支与远端同步，PR草稿可合并状态CLEAN；本次CI证据补记作为后续真实文档提交。记录补写时2026-11-10 23:44（Asia/Shanghai），精确最终提交时间以Git为准。
