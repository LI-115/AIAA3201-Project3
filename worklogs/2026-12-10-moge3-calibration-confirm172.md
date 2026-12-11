# 2026-12-10 · 冻结校准参数与 172 张独立确认

- Codex 实施与复核，人工复核待进行。
- 分支 `docs/final-report-draft`，改动留在本地。
- 2026-12-10，Asia/Shanghai。

## 冻结与输入

按用户要求，使用拟合集 623 张的一步 FP32 米制输出重新拟合两个候选，在运行确认图之前写入[冻结记录](../assets/diagnostics/moge3_calibration_freeze_20261210.json)。冻结文件 SHA-256 为 `b2fac6a83af58ca9652303e018f33956c481fa286c51cee58b357abfb9d229e0`，包含 623 个预测哈希、数据/源码/推理配置、拟合约束和确认验收条件。单倍率为 1.0557867451，两参数的尺度与指数为 1.1004308866 和 0.9516307340。冻结文件双端核验之后，启动 172 张确认图导出。启动时 A6000 有 6,666 MiB 空闲，利用率为 6%。

## 复核命令

```bash
python3 scripts/confirm_moge3_calibration.py freeze --data "$NYU_DATA" \
  --manifest "$FIT_MANIFEST" --fit-run "$MOGE3_FLOAT_RUN" --freeze "$CALIBRATION_FREEZE"
python3 scripts/confirm_moge3_calibration.py export --data "$NYU_DATA" --splits "$NYU_SPLITS" \
  --manifest "$FIT_MANIFEST" --freeze "$CALIBRATION_FREEZE" --source "$MOGE3_SOURCE" \
  --checkpoint "$MOGE3_WEIGHTS" --output "$CONFIRM_FLOATS"
python3 scripts/confirm_moge3_calibration.py evaluate --data "$NYU_DATA" \
  --manifest "$FIT_MANIFEST" --freeze "$CALIBRATION_FREEZE" --run "$CONFIRM_FLOATS" \
  --output "$CONFIRM_RESULTS"
```

导出复用固定一步的配置和评价协议。确认导出和评价均校验冻结参数及脚本哈希，只接受预登记的 172 张开发图。评价使用同一组原始深度读入三种方法；无根据确认结果重拟合的步骤。test654 保持留出。

## 证据及结论

GPU 完成 172/172 张并正常退出。下载原始深度和逐图记录，按冻结参数和本地 GT 计算三组。逐张核验浮点 SHA-256 和原始指标。独立核对 172 个官方 ID 及 49 个确认场景与 200 个拟合场景全互斥；用归档 CSV 复算三组均值和配对差。脚本编译、仓库检查及 diff 空白检查均通过。

单倍率和两参数在确认集全部三项 AbsRel 均值均低于原始一步。单倍率全图和带外略低，两参数边界带略低；两者差值的场景重采样区间跨零。以用户优先指定的全图和带外表现，单倍率保留为优先候选。没有根据确认结果重新拟合，也未运行 test654。[确认结果](../results/part3-improvement/moge3_calibration_confirm172_20261210/README.md)
