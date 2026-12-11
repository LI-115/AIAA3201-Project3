# 2026-12-10 · MoGe-3 同焦点背景虚化及报告更新

- Codex 实施与复核，人工审阅待进行。
- 分支 `docs/final-report-draft`，改动在本地。
- 日期 2026-12-10，Asia/Shanghai。

## 目标与改动

从已保存的 MoGe-3 一步浮点深度生成同焦点背景虚化。沿用已有的三个 NYU 开发案例、相同焦点坐标和同一渲染器。新图代替英文报告第 6 节的旧应用图，Part 3 指标和冻结记录保留。三个案例及参数见[结果说明](../results/application/moge3_calibration_blur_20261210/README.md)。

## 复现与验证

```bash
python3 scripts/render_moge3_calibration_blur.py --data "$NYU_DATA" \
  --fit-run "$MOGE3_FLOAT_RUN" --confirm-run "$CONFIRM_FLOATS" --output "$BLUR_RUN"
```

核对冻结倍率和三份原始深度哈希；从发布 PNG 独立重算共享焦平面、全图与裁剪变化比例，并重新实现 smoothstep 混合后对比六张渲染，像素完全相同。以 `latexmk` 重编译报告，以 `pdftoppm -r 110 -png` 检查全部七页，正文六页，参考文献独立一页。复核 PDF 表中的原 test654 数据与应用图未被截断。执行 `python3 scripts/verify_repository.py` 和 `git diff --check` 通过。没有运行 test654 或任何模型推理。

## 接续

报告和应用静态图已更新。可直接使用此三图应用对照进入演示包。受控校准开销测量和最终视频/应用打包仍待做。
