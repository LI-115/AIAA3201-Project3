# AIAA3201 Project 3 · Metric Depth & Video Consistency

[最终报告与 PDF](reports/final/README.md) · [最终测试与复现](results/part3-improvement/moge3_single_scale_test654_20261210/README.md)。

两人合作的计算机视觉课程项目：双目几何 → 逐帧相对深度 → 单图米制深度 → 视频一致性 → 一个受控改进 → 深度应用。当前使用冻结预训练模型，没有从头训练。

GitHub：<https://github.com/LI-115/AIAA3201-Project3>，按当前要求设为**私有**。队友账号 `zzeng748`；协作访问与邀请状态见 [工作日志](WORKLOG.md)，A/B分工仍为建议。

## 提交版入口

提交版分支为 `submission/project3-final`。最终报告以冻结的 MoGe-3 ViT-L 固定一步和开发集单倍率校准为 Part 3，保留课程 UniDepthV2 ViT-S 基线。用相同的 654 张原始 MoGe-3 预测做配对对照，全图 AbsRel 相对下降 14.19%。[选型与确认](results/part3-improvement/moge3_calibration_confirm172_20261210/README.md) · [冻结与最终评价](results/part3-improvement/moge3_single_scale_test654_20261210/README.md) · [演示包说明](reports/final/README.md#demo-package)

## 从这里开始

| 读者 / 目的 | 入口 |
|---|---|
| 队友先理解项目 | [6页中文导读](docs/team_guide/README.md) · [可转发PDF](output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf)（11月16日知识点快照；最新进度见STATUS） |
| 第一次加入项目 | [环境与目录](docs/setup/README.md) → [数据准备](docs/data/README.md) |
| 查看完成与待办 | [STATUS.md](STATUS.md) |
| 两人分工、分支与合并 | [协作约定](docs/collaboration/README.md) → [CONTRIBUTING.md](CONTRIBUTING.md) |
| 查看实际工作记录 | [WORKLOG.md](WORKLOG.md) → [逐次记录](worklogs/README.md) |
| 让另一个 AI 接手 | [AI_HANDOFF.md](AI_HANDOFF.md) → [可复制提示词](docs/ai/README.md) |
| 核验已有结果 | [结果索引](results/README.md) → [源码与资产](assets/README.md) |

## 每部分进度与 README

| 部分 | 当前状态（2026-12-11） | 详细说明 |
|---|---|---|
| Part 1-A · StereoSGBM / Middlebury | **15 场景已完成并核验** | [README](docs/parts/part1a-stereo/README.md) |
| Part 1-B · Depth Anything V2-Small | 正式70帧及双端审计PASS；同源并排/审计完成，已记录一名用户主观视频反馈 | [README](docs/parts/part1b-framewise/README.md) |
| Part 2-A · UniDepthV2 / NYU | **795 开发图 + 654 测试图全部核验** | [README](docs/parts/part2a-nyu/README.md) |
| Part 2-B · Video Depth Anything-Small | 正式70帧/4窗口及双端审计PASS；已记录用户主观视频反馈 | [README](docs/parts/part2b-video/README.md) |
| Part 3 · 一个改进与消融 | 冻结的 MoGe-3 单倍率通过独立确认和完整 test654；全图 AbsRel 降 14.19% | [README](docs/parts/part3-improvement/README.md) |
| 深度应用 | 原始与校准 MoGe-3 已对照 3 个同焦点开发案例 | [README](docs/parts/application/README.md) |
| 报告、演示与提交 | 最终报告已编译，本地深度演示包已解压验收，Canvas 提交待办 | [README](docs/parts/report-submission/README.md) |

最终报告中的视频结论以同源 70 帧定性比较及一次人工播放观察为依据。

## 已验证结果

| 实验 | 数量 | 结果 |
|---|---:|---|
| StereoSGBM / Middlebury trainingQ | 15 场景 | 场景等权 MAE **1.9743 px**，有效覆盖率 **75.98%** |
| UniDepthV2 ViT-S / NYU 开发集 | 795 图 | AbsRel **0.117945**，RMSE **0.430373 m**，δ1 **88.42%** |
| UniDepthV2 ViT-S / NYU 测试集 | 654 图 | AbsRel **0.114540**，RMSE **0.398839 m**，δ1 **89.23%** |
| MoGe-3 固定一步 / NYU 测试集 | 654 图 | AbsRel **0.091172**，RMSE **0.352079 m**，δ1 **93.79%** |
| MoGe-3 固定一步 + 冻结单倍率 / NYU 测试集 | 654 图 | AbsRel **0.078231**，RMSE **0.321332 m**，δ1 **95.06%** |

NYU 测试集记录平均 `infer()` 耗时 **33.73 ms/图**、PyTorch 峰值 allocated **0.4753 GiB**，RTX A6000、官方 FP16 autocast / FP32 参数、网络输入 `1×3×490×644`。计时不含读取、加载、指标和保存，未独立核实同期 GPU 占用。双目 CPU 和单目 GPU 的速度不能直接比较。

NYU 原始浮点预测在本地逐张重算，与服务器表格、汇总完全一致；模型、代码和协议已冻结。参见 [NYU 证据](results/part2a-nyu/README.md)。这是课程协议结果，未声称复现论文原分数。

## Part 3 与应用复现

1. 按[实验入口](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md)准备固定 MoGe-3 源码、权重与独立 CUDA 环境。课程数据的获取与校验见[数据准备](docs/data/README.md)。
2. 复用[拟合集交叉验证](results/part3-improvement/moge3_fit623_calibration_20261210/README.md)和[场景独立确认](results/part3-improvement/moge3_calibration_confirm172_20261210/README.md)的冻结产物。完整测试命令及证据见[最终评价](results/part3-improvement/moge3_single_scale_test654_20261210/README.md)。
3. 应用与成本见[同焦点虚化](results/application/moge3_calibration_blur_20261210/README.md)及[配对效率](results/part3-improvement/moge3_calibration_efficiency_20261211/README.md)。此前的[局部边缘细化](results/part3-improvement/test654_local_edge_20261120/README.md)保留为探索记录。

共享`project3_depth`包已核查：核心数据已用于基线，额外BMX/tennis只有RGB和二值mask，可选展示不构成第二套深度监督训练集。[用途与后续比较条件](reports/midterm_video/DATASET_SCOPE_REVIEW.md)。

## 2026-11-15存储保全

已核验本地核心结果并补备份服务器独有文件：554个选定科研文件中404个已有本地副本、150个新增文件已传回并逐项核对SHA；环境规格已保存，未删除服务器文件。当前home已链接至第二数据盘，空间状况与早先满盘通知不同，但自己的home仍约27GiB；[证据与清理条件](results/preservation/20261115/README.md)。这不是全home或完整Linux环境备份。

## 快速检查（无 GPU、无需下载数据）

在仓库根目录，Python 3.12：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-checks.txt
.venv/bin/python scripts/check_stereo_protocol.py
.venv/bin/python scripts/check_nyu_protocol.py
.venv/bin/python scripts/check_nyu_diagnostics.py
.venv/bin/python scripts/check_framewise_io.py
.venv/bin/python scripts/check_video_contract.py
.venv/bin/python scripts/check_shared_video_frames.py
.venv/bin/python scripts/verify_repository.py
```

GPU 安装与数据获取见各部分 README。仓库以此目录为根；不用 `cd project3`。已有服务器环境继续复用，不能把 Mac 的 venv 复制到 Linux。

## 文件组织

```text
scripts/             已实现的准备、推理、指标和复核脚本
docs/setup/          环境、服务器迁移和安装说明
docs/data/           数据、划分、哈希及文件路径
docs/parts/          七部分的目标、命令、产物与验收
docs/collaboration/  两人分工、任务编号、共享 GPU 约定
docs/ai/             AI 交接说明与任务提示词
assets/              固定源码/权重清单、原始脚本哈希与来源
results/             已验证的指标、审计和少量预览
worklogs/            每次实际工作、结论和下一步
reports/             100 帧素材核查等证据
```

`data/`、`checkpoints/`、`third_party/`、`outputs/`、`envs/` 为本机或服务器运行目录，默认不提交。原始实验目录继续保存完整数据、权重与浮点预测；此仓库是可共享的代码、证据和协作文档副本。导出时仅把证据中的机器绝对路径改为相对路径，数值字段保留，转换可追溯至 [export_provenance.json](assets/export_provenance.json)。

## 来源与使用

课程链接见 [course_sources.json](assets/course_sources.json)，上游来源与许可证说明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。课程 PDF、数据全集、模型权重和第三方源码通过官方链接取得。当前原创部分尚未选择开源许可证；公开可见性本身不授予第三方额外使用许可。最终课程版本、截止日期、AI 使用说明要求仍需两位成员核对 Canvas。
