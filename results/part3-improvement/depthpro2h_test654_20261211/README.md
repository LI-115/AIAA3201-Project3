# Depth Pro 2 H+ · NYU 同协议外部对照

比较原始 Depth Pro 2 H+、MoGe-3 固定一步与同一步预测加冻结单倍率。MoGe-3 两组复用[已有 654 张逐图成绩](../moge3_single_scale_test654_20261210/per_image.csv)。本轮校验其 SHA-256、官方图像 ID 顺序和场景分组。

## 完整 test654 验收

Depth Pro 2 H+ 导出 654/654 张原始预测。5 张图（NYU 118、280、390、1163、1302）共出现 827 个正无穷值，其中 284 个落在评价裁剪和有效 GT 支持内。协议在整张原始预测上检查有限性，再应用裁剪与深度范围。评价入口显式失败，H+ 无可报告的课程协议成绩及配对置信区间。保留原始输出和全部官方 ID，未删除样本或更改失败规则。[导出日志](test654.log) · [全部预测哈希和异常像素审计](export_audit.json) · [结果状态](outcome.json)

| 方法 | 全图 AbsRel ↓ | 带外 AbsRel ↓ | 边界带 AbsRel ↓ | RMSE ↓ | δ1 ↑ |
|---|---:|---:|---:|---:|---:|
| Depth Pro 2 H+ 官方输出 | 协议失败 | — | — | — | — |
| MoGe-3 固定一步 | 0.091172 | 0.085936 | 0.122171 | 0.352079 m | 93.786% |
| MoGe-3 固定一步 + 冻结校准 | 0.078231 | 0.072311 | 0.113452 | 0.321332 m | 95.056% |

MoGe-3 校准减原始的配对差值及 95% 场景重采样区间如下。

| 指标 | 差值 | 95% 区间 |
|---|---:|---:|
| 全图 AbsRel | −0.012940 | [−0.016830, −0.008854] |
| 带外 AbsRel | −0.013625 | [−0.017653, −0.009412] |
| 边界带 AbsRel | −0.008720 | [−0.012008, −0.005333] |
| RMSE | −0.030748 m | [−0.040668, −0.020625] m |
| δ1 | +1.2694 个百分点 | [+0.6064, +1.9898] 个百分点 |

这次外部对照确认了原始 H+ 与既定有限值规则的兼容性问题，无法据此判断两套方案的米制精度排名。

## 预先固定的比较协议

Depth Pro 2 使用单张原始 NYU RGB、官方输入归一化、官方焦距估计器和 BF16 autocast。输出为 480×640 米制深度，导出 float32 数组；官方计算得到的非有限深度原样记录，按课程规则无法形成合规全测试成绩时显式失败。NYU 评价复用课程代码，使用 filled GT、固定 crop、[0.001,10] m 范围及逐图等权。所有模型使用同一测试顺序和 GT 支持，不进行测试集尺度拟合。用固定随机种子 20261210 做 2,000 次配对场景重采样，每次仍以图像等权重计算差值。主指标为全图 AbsRel，同时报告带外、边界带、RMSE 和 δ1。

- [Apple 官方代码](https://github.com/apple-aiml-research/ml-depth-pro-2/tree/aa389cbb0b74341664ed663a0966c859905cd6c0)
- [官方 H+ 权重与配置](https://huggingface.co/apple/DepthPro2-H/tree/68426c789f75a7c760273e857222625b4fe69576)；[官方焦距权重](https://huggingface.co/apple/DepthPro2-focal/tree/622659d44a2002cf9ae4333f2569afa938290d9a)
- [实验入口](../../../scripts/evaluate_depthpro2h_nyu.py)；[课程评价函数](../../../scripts/nyu_protocol.py)

## 运行与核验

[单图验收记录](smoke497.json)已通过。NYU 497 输出 480×640 float32，深度范围为 0.539–3.011 m，所有像素有限且为正，焦距为 530.516 px。取回原始预测核对 SHA-256，再从本机已校验的 filled GT 独立计算指标，与服务器最大绝对差小于 1e-12。

完整导出启动时 A6000 可用 24,317 MiB，利用率 10%，有其它驻留进程。服务器独立读回并验证全部 654 张原始预测的 SHA-256、形状、类型和异常数量。本机从官方 NYU 数据复核全部五张异常预测，重算已有 MoGe-3 的配对统计。完整原始数组留个人 scratch，取回的异常数组保留在本地忽略的输出目录。

在独立环境和对应变量下执行：

```sh
python scripts/evaluate_depthpro2h_nyu.py smoke \
  --data "$NYU" --splits "$SPLITS" --source "$APPLE_SOURCE" \
  --weights "$APPLE_HPLUS" --focal "$APPLE_FOCAL" --output "$SMOKE"
python scripts/evaluate_depthpro2h_nyu.py test-export \
  --data "$NYU" --splits "$SPLITS" --source "$APPLE_SOURCE" \
  --weights "$APPLE_HPLUS" --focal "$APPLE_FOCAL" \
  --smoke "$SMOKE/completed.json" --output "$TEST_EXPORT"
python scripts/evaluate_depthpro2h_nyu.py evaluate \
  --data "$NYU" --splits "$SPLITS" --run "$TEST_EXPORT" \
  --moge-csv results/part3-improvement/moge3_single_scale_test654_20261210/per_image.csv \
  --output "$COMPARISON"
```
