# AIAA3201 Project 3 · Metric Depth & Video Consistency

两人合作的计算机视觉课程项目：双目几何 → 逐帧相对深度 → 单图米制深度 → 视频一致性 → 一个受控改进 → 深度应用。当前使用冻结预训练模型，没有从头训练。

GitHub：<https://github.com/LI-115/AIAA3201-Project3>，按当前要求设为**私有**。队友账号 `zzeng748`；协作访问与邀请状态见 [工作日志](WORKLOG.md)，A/B分工仍为建议。

## 从这里开始

| 读者 / 目的 | 入口 |
|---|---|
| 第一次加入项目 | [环境与目录](docs/setup/README.md) → [数据准备](docs/data/README.md) |
| 查看完成与待办 | [STATUS.md](STATUS.md) |
| 两人分工、分支与合并 | [协作约定](docs/collaboration/README.md) → [CONTRIBUTING.md](CONTRIBUTING.md) |
| 查看实际工作记录 | [WORKLOG.md](WORKLOG.md) → [逐次记录](worklogs/README.md) |
| 让另一个 AI 接手 | [AI_HANDOFF.md](AI_HANDOFF.md) → [可复制提示词](docs/ai/README.md) |
| 核验已有结果 | [结果索引](results/README.md) → [源码与资产](assets/README.md) |

## 每部分进度与 README

| 部分 | 当前状态（2026-11-12） | 详细说明 |
|---|---|---|
| Part 1-A · StereoSGBM / Middlebury | **15 场景已完成并核验** | [README](docs/parts/part1a-stereo/README.md) |
| Part 1-B · Depth Anything V2-Small | 正式70帧推理及双端审计PASS；与VDA比较待完成 | [README](docs/parts/part1b-framewise/README.md) |
| Part 2-A · UniDepthV2 / NYU | **795 开发图 + 654 测试图全部核验** | [README](docs/parts/part2a-nyu/README.md) |
| Part 2-B · Video Depth Anything-Small | Linux/CUDA smoke通过；正式70帧服务器预检通过；等待GPU空闲 | [README](docs/parts/part2b-video/README.md) |
| Part 3 · 一个改进与消融 | 开发集诊断和方案尚待开展 | [README](docs/parts/part3-improvement/README.md) |
| 深度应用 | 暂定背景虚化，尚未实现 | [README](docs/parts/application/README.md) |
| 报告、演示与提交 | 尚未完成 | [README](docs/parts/report-submission/README.md) |

Part 1 和 Part 2 各还有视频部分；不能因为两项静态实验完成就标记全部完成。

## 已验证结果

| 实验 | 数量 | 结果 |
|---|---:|---|
| StereoSGBM / Middlebury trainingQ | 15 场景 | 场景等权 MAE **1.9743 px**，有效覆盖率 **75.98%** |
| UniDepthV2 ViT-S / NYU 开发集 | 795 图 | AbsRel **0.117945**，RMSE **0.430373 m**，δ1 **88.42%** |
| UniDepthV2 ViT-S / NYU 测试集 | 654 图 | AbsRel **0.114540**，RMSE **0.398839 m**，δ1 **89.23%** |

NYU 测试集记录平均 `infer()` 耗时 **33.73 ms/图**、PyTorch 峰值 allocated **0.4753 GiB**，RTX A6000、官方 FP16 autocast / FP32 参数、网络输入 `1×3×490×644`。计时不含读取、加载、指标和保存，未独立核实同期 GPU 占用。双目 CPU 和单目 GPU 的速度不能直接比较。

NYU 原始浮点预测在本地逐张重算，与服务器表格、汇总完全一致；模型、代码和协议已冻结。参见 [NYU 证据](results/part2a-nyu/README.md)。这是课程协议结果，未声称复现论文原分数。

## 当前优先级

1. **T02 已验收**：VDA 固定资产、独立Linux环境、CUDA FP16 / 518的1/23真实帧smoke及服务器/本地精确输入审计通过；参见 [本轮证据](results/part2b-video/README.md)。新正式入口已实现，两模型读取同一持久PNG清单；70帧输入与严格资产预检通过；DAV2正式70帧已运行并双端审计，VDA等待GPU空闲。
2. **按老师澄清推进正式70帧对照**：2026-11-11用户转述“超过100用100，不足取全部”，即 `min(真实源帧数,100)`；指定视频正式使用全部70帧。[来源记录](assets/video/course_protocol_20261111.json)、[输入证据](results/video-inputs/README.md)、[运行命令](docs/parts/video-comparison.md)。2026-11-12认证已恢复，两个原环境对完整70PNG和资产预检PASS；DAV2已在空闲门禁通过后完成70帧及双端审计；VDA启动前又有活动任务，继续按用户要求等待。
3. 完成逐帧模型与视频模型的同片段对照，再开展 Part 3。开发集误差诊断可先准备，参数只用开发集选择。
4. 实现一个应用，整理 CVPR 模板报告、视频、公开仓库和提交材料。

## 快速检查（无 GPU、无需下载数据）

在仓库根目录，Python 3.12：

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
