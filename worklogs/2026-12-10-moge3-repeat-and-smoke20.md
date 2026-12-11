# 2026-12-10 · MoGe-3 重复波动定位和 20 张图对照

- Codex 实施与复算。人工复核待进行。
- 分支 `docs/final-report-draft`。本次修改保留在本地工作区。
- 记录日期 2026-12-10，Asia/Shanghai。开始时间未记录。

## 目标与改动

先用 ID 497 定位三步重复预测的波动，再执行登记的 20 张开发图固定 1/3 步对照。新增 GPU 跟踪和 CPU 复核入口。20 张计时禁用 FlexGEMM 自动调参及缓存，每图每模式加一次未计时预热，保留每组三次同步计时的原方案与像素容差。

## 输入与关键命令

复用已核验的独立 Linux CUDA 12.8 环境、固定源码与权重。显式设置 `FLEX_GEMM_AUTOTUNE_MODE=never`、`FLEX_GEMM_USE_AUTOTUNE_CACHE=0` 和 `FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE=0` 后运行对照跟踪和正式的 20 张验证。默认配置的同图跟踪使用现有 FlexGEMM 默认值。环境路径见本机上下文。

```bash
python3 scripts/moge3_repeat_trace.py --data "$NYU_DATA" --source "$MOGE3_SOURCE" \
  --checkpoint "$MOGE3_WEIGHTS" --output nyu497-trace.json
python3 scripts/moge3_nyu_smoke.py --data "$NYU_DATA" --splits "$NYU_SPLITS" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json \
  --source "$MOGE3_SOURCE" --checkpoint "$MOGE3_WEIGHTS" \
  --count 20 --warmup-per-image --output "$MOGE3_RUN"
python3 scripts/audit_moge3_smoke.py --data "$NYU_DATA" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json --run "$MOGE3_RUN"
```

## 证据与核验

[跟踪与固定步数对照证据](../results/part3-improvement/moge3_smoke20_20261210/README.md)。跟踪在相同稀疏输入下复现输出偏差，完整三步运行在第二步开始出现离散体素坐标差异。20 张均来自预登记的 dev795 拟合集。保持 test654 与 172 张确认集留出。

固定一步 439.98 ms、三步 622.80 ms，前者快 29.35%，全图 AbsRel 分别为 0.097108 和 0.097567。固定三步 20/20 张超出像素容差，重复预测的最大全图 AbsRel 变化为 4.51e-6、最大像素深度差为 39.55 mm。服务器按设计记录超差并以非零状态退出，20 张质量、用时与预测文件均齐全。下载 20 份原始 NPZ 后，在本地逐张复算精度及 120 条重复比较值，全部匹配，哈希写入结果摘要。仓库检查、Python 编译和 `git diff --check` 通过。

## 结论、限制与下一步

已完成同图诊断及 20 张固定步数对照，像素一致性作为已复现的限制。后续应在 623 张拟合集检验三步的逐图收益与第一步分数是否相关，并保留固定一步作为独立效率对照。待开发结果支持自适应的收益再进入留出确认。
