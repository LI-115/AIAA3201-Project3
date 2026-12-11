# Depth Pro 2 H+ · 正无穷映射到 10 m 的补充评估

本分析复用同一批 654 张原始浮点预测。评价前只把 H+ 的正无穷映射为既有预测上限 10 m，保留其余课程评价设置和 MoGe-3 逐图结果。NaN 和负无穷仍会显式失败。保留[原协议失败结果](../depthpro2h_test654_20261211/outcome.json)及[原始预测哈希](../depthpro2h_test654_20261211/export_audit.json)。这条规则是在观察到失败后追加的敏感性分析。

## 正无穷来源

Apple 官方预测头以 ReLU 输出非负的归一化逆深度。米制输出按 `focal_px / (width × inverse_depth)` 换算，零逆深度对应正无穷。官方文档将无穷远区域描述为可能输出正无穷的例子。将已保存的异常像素叠加到五张 RGB，异常都落在窗户或百叶窗区域，与模型将这些区域估为极远相符。归档没有保存逆深度中间量，无法逐像素直接验证除数。[官方预测头](https://github.com/apple-aiml-research/ml-depth-pro-2/blob/aa389cbb0b74341664ed663a0966c859905cd6c0/src/depth_pro_2/network/decoder.py) · [官方米制转换](https://github.com/apple-aiml-research/ml-depth-pro-2/blob/aa389cbb0b74341664ed663a0966c859905cd6c0/src/depth_pro_2/model.py)

5 张图共替换 827 个像素，其中 284 个位于裁剪内的有效 GT 区域。654 张均参与统计。

## 三组结果

| 方法 | 全图 AbsRel ↓ | 带外 AbsRel ↓ | 边界带 AbsRel ↓ | RMSE ↓ | δ1 ↑ |
|---|---:|---:|---:|---:|---:|
| Depth Pro 2 H+，+∞ 映射到 10 m | 0.115159 | 0.108794 | 0.149349 | 0.494661 m | 89.852% |
| MoGe-3 固定 1 步 | 0.091172 | 0.085936 | 0.122171 | 0.352079 m | 93.786% |
| MoGe-3 固定 1 步 + 冻结单倍率 | 0.078231 | 0.072311 | 0.113452 | 0.321332 m | 95.056% |

以 215 个拍摄场景为单位配对重采样 2,000 次，仍对样本中图像等权。下表各单元格为前者减后者的 95% 区间。差值点估计和其余指标见[汇总](summary.json)与[逐图表](per_image.csv)。

| 配对 | 全图 AbsRel | 带外 AbsRel | 边界带 AbsRel |
|---|---:|---:|---:|
| MoGe-3 原始 − H+ | [−0.034054, −0.014201] | [−0.033076, −0.013105] | [−0.036373, −0.018147] |
| MoGe-3 校准 − H+ | [−0.045003, −0.029172] | [−0.044918, −0.028675] | [−0.043058, −0.028776] |
| MoGe-3 校准 − MoGe-3 原始 | [−0.016830, −0.008854] | [−0.017653, −0.009412] | [−0.012008, −0.005333] |

使用这项补充规则时，校准 MoGe-3 的全图 AbsRel 比 H+ 低 32.07%，配对差为 −0.036928。结论适用于当前测试集、模型配置和正无穷处理方式。

## 复现

运行[独立 CPU 入口](../../../scripts/score_depthpro2h_posinf_cap.py)，使用已导出的 H+ 浮点目录和已冻结的官方 NYU 文件。

```sh
python scripts/score_depthpro2h_posinf_cap.py \
  --data "$NYU" --splits "$SPLITS" --run "$TEST_EXPORT" \
  --moge-csv results/part3-improvement/moge3_single_scale_test654_20261210/per_image.csv \
  --strict-outcome results/part3-improvement/depthpro2h_test654_20261211/outcome.json \
  --export-audit results/part3-improvement/depthpro2h_test654_20261211/export_audit.json \
  --output "$COMPARISON"
```

服务器读回并通过全部 654 个原始浮点哈希。取回紧凑表后，在本机独立复算三组均值和 15 个配对区间，核对两组 MoGe-3 逐图成绩与原归档完全一致，并从五张异常图重新计算映射后的五项指标。没有重新推理或调参。
