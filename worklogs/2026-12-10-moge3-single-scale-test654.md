# 2026-12-10 · MoGe-3 固定一步单倍率最终测试

- Codex 执行与复核，人工复核待进行。
- 分支 `docs/final-report-draft`，当前改动在本地。
- 日期 2026-12-10，Asia/Shanghai。

## 授权、参数和预先锁定

用户根据 172 张场景留出确认的全图和带外误差选择单倍率，用既有冻结参数执行一次 test654，测试完成后保持参数固定。保留原始一步对照，两组使用同一次官方模型的 FP32 米制输出。校准在原评价深度范围内将尺度乘以 **1.0557867451445566**，并再次裁剪至 [0.001,10] m。冻结文件原样复用，SHA-256 `b2fac6a83af58ca9652303e018f33956c481fa286c51cee58b357abfb9d229e0`。[原始冻结](../assets/diagnostics/moge3_calibration_freeze_20261210.json) · [测试前登记](../assets/diagnostics/moge3_single_scale_test654_gate_20261210.json)

确认 test654 使用固定 `splits.mat` 的 `testNdxs` 原顺序。已核验数据、划分、冻结文件及运行代码哈希。启用原课程 filled GT、固定裁剪、有效深度范围、非有限预测检查、逐图等权聚合和 GT 跳变带定义，不做 GT 尺度对齐。启动前 A6000 有 30,225 MiB 空闲。保留其他驻留或活跃进程；本轮不计时。

## 执行命令

```bash
# GPU，沿用 MoGe-3 已验收的独立环境和 FlexGEMM 配置。
python3 scripts/evaluate_moge3_single_scale_test654.py export --data "$NYU_DATA" \
  --splits "$NYU_SPLITS" --freeze "$CALIBRATION_FREEZE" --source "$MOGE3_SOURCE" \
  --checkpoint "$MOGE3_WEIGHTS" --output "$TEST_FLOATS"
# CPU，对独立核验的完整浮点输出只计算原始和冻结单倍率。
python3 scripts/evaluate_moge3_single_scale_test654.py evaluate --data "$NYU_DATA" \
  --splits "$NYU_SPLITS" --freeze "$CALIBRATION_FREEZE" --run "$TEST_FLOATS" \
  --output "$TEST_RESULTS"
```

使用独立 test654 运行目录。按同一输出锁等全部 654 份浮点与记录齐全后才下载并提交汇总。原始运行位置见本机上下文。

## 结果与独立核验

GPU 正常退出并导出 654/654 张固定一步深度。下载全部浮点和逐图记录，按原课程 GT 核查全部 654 份 SHA-256 和原始误差。冻结的单倍率对应全图 AbsRel 0.078231、带外 0.072311、边界带 0.113452，相对原始降低 14.19%、15.85%、7.14%。按原有规则只评价授权的原始和单倍率两组。冻结文件及测试脚本哈希与执行前记录一致。

独立 CSV 核查官方 test654 顺序与覆盖、三项配对差值和受益图数；对首、中、末三张使用直接乘法校准逐项复算，均匹配。仓库检查、Python 编译和 `git diff --check` 通过。[最终证据及结论](../results/part3-improvement/moge3_single_scale_test654_20261210/README.md)

## 接续

最终评估已完成，参数保持冻结。后续报告引用此次最终 test654 表及同图对照证据，保留原始预测与评估日志。
