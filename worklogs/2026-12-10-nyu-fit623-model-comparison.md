# 2026-12-10 · 同一拟合集的三模型对照

- Codex 执行与复核，人工复核待进行。
- 分支 `docs/final-report-draft`，当前改动在本地工作区。
- 日期 2026-12-10，Asia/Shanghai。

## 目标和改动

依用户要求，在预登记的 623 张拟合图上比较 UniDepthV2 ViT-S、MoGe-3 ViT-L 固定一步和 MoGe-2 ViT-L。用官方 1-based ID 配对已有 UniDepthV2 的米制误差和 11 月 15 日的区域表，核对两份档案的全图指标、区域支持和索引。复用已审计的 MoGe-3 一步预测指标。MoGe-2 使用固定源码、官方本地 checkpoint 和同一 NYU 评价函数。本轮只运行拟合集及其中的第一张接口检查图。

## 输入与关键命令

MoGe-2 使用作者仓库 `Ruicheng/moge-2-vitl`，权重 revision `39c4d5e957afe587e04eec59dc2bcc3be5ecd968`，预期 SHA-256 `3eefd4abb2102f38f12b2d1992e5ff15e4923e5431c67dd494afe157e0111cd5`。复用 MoGe 官方固定源码 `74fbce054ebed49800de42d0ad0e83495065719a` 和原位独立 Linux CUDA 12.8 环境。默认分辨率级别 9、FP32、RGB-only、自估焦距，取稠密深度。原始浮点预测保存到忽略目录，供本地复算。[官方权重](https://huggingface.co/Ruicheng/moge-2-vitl/commit/39c4d5e957afe587e04eec59dc2bcc3be5ecd968)

```bash
# 先比较已有档案
python3 scripts/compare_nyu_fit623_baselines.py --manifest "$FIT_MANIFEST" --output "$PARTIAL_COMPARISON"
# 在现有独立 CUDA 环境中执行 MoGe-2。首次用 --smoke 和独立输出目录验证 ID 497
python3 scripts/moge2_fit623.py --data "$NYU_DATA" --splits "$NYU_SPLITS" \
  --manifest "$FIT_MANIFEST" --source "$MOGE_SOURCE" \
  --checkpoint "$MOGE2_WEIGHTS" --output "$MOGE2_RUN"
# 下载全量预测后独立复算和汇总
python3 scripts/compare_nyu_fit623_baselines.py --manifest "$FIT_MANIFEST" \
  --moge2-run "$MOGE2_RUN" --data "$NYU_DATA" --output "$COMPARISON"
```

## 归档对比证据

固定一步在 623 张上全图 AbsRel 为 0.095378、边界带为 0.124396。UniDepthV2 分别为 0.113902 与 0.142831。固定一步的逐图全图/边界带误差分别有 352/382 张较低。两份 UniDepthV2 档案的逐图全图指标一致，均无重新推理。

## MoGe-2 GPU 验收与运行

权重已在本机和服务器双端重算，SHA-256 与作者公示一致。服务器首次运行前剩余显存约 24 GiB。ID 497 单图通过，输出有限的 480×640 米制深度，AbsRel 为 0.0578068。接着完成 623/623 张，官方级别 9 实际使用 3,600 tokens，GPU 运行正常退出。收集后下载逐图记录及深度供独立复算，原始产物位置见本机上下文。

## 本地复算及结论

通过 SSH 下载全量 623 张 MoGe-2 预测和逐图记录。仅使用对应的本地 filled GT 样本逐图重算指标，并校验每个预测文件的 SHA-256，全部匹配。通过独立 CSV 读回复核三个模型的逐图覆盖与等权平均。场景配对重采样、逐图胜率和完整计算版本附在同图结果。脚本编译、仓库检查和 `git diff --check` 均通过。[结果与证据](../results/part3-improvement/nyu_fit623_model_comparison_20261210/README.md)

MoGe-3 固定一步在拟合集的全图与边界带 AbsRel 均低于 MoGe-2，使固定一步继续作为本项目的改进基线。确认集、测试集保持留出。暂无跨模型延迟结论。
