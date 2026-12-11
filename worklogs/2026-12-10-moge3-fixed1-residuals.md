# 2026-12-10 · MoGe-3 固定一步剩余误差诊断

- Codex 执行与核验，人工复核待进行。
- 分支 `docs/final-report-draft`，更新暂留工作区。
- 2026-12-10，Asia/Shanghai。

## 目标和改动

选定固定一步为基线，分析 623 张的主要误差分布。对齐已归档逐图全图及区域指标，重算对应 GT 区域占比、误差贡献、场景类型与尾部案例。仅在已有 20 张哈希可核验的原始深度上复算方向性误差及 GT 单倍率诊断。交付[诊断、证据和校准实验方向](../results/part3-improvement/moge3_fixed1_residuals_20261210/README.md)。

## 输入和验证命令

```bash
python3 scripts/diagnose_moge3_fixed1_residuals.py --data "$NYU_DATA" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json \
  --comparison results/part3-improvement/nyu_fit623_model_comparison_20261210/per_image.csv \
  --smoke-summary results/part3-improvement/moge3_smoke20_20261210/summary.json \
  --smoke-run outputs/moge3_nyu20_20261210 --output "$MOGE3_RESIDUALS"
python3 scripts/verify_repository.py
git diff --check
```

校验数据、拟合集名单、20 份原始深度文件哈希。仅访问已登记 623 图的 filled GT 与场景元数据。逐张核对 20 个原始 AbsRel 与已归档结果一致；独立读取输出 CSV，把两区域均值按像素数重新加权，623 条均与原全图误差一致。独立复算区域贡献和场景贡献。编译、仓库检查与 diff 空白检查通过。

## 结论与接续

带外贡献 80.11%，卧室和客厅合计贡献 37.38%，浴室平均误差高且覆盖 27 个场景。20 张深度诊断支持先检验米制尺度与距离范围压缩。推荐以单调的深度依赖校准作为一个改进方向，对照原始输出和单倍率。应保存拟合集的完整一步预测，分场景拟合后看折外结果。未运行新 GPU 推理，未访问确认集或测试集样本进行分析。
