# Part 1-A：双目几何基线

状态：**已完成** Middlebury trainingQ 15 场景，无需为了交接再跑。作用是展示传统匹配、像素视差、标定和米制深度之间的关系。

## 已做了什么

1. 官方输入及左视图真值 ZIP 通过哈希，按场景核验左右图、标定和 PFM。
2. 使用 OpenCV StereoSGBM，单线程 CPU，各场景 warmup 后记录 matcher.compute 时间。
3. OpenCV 定点视差除以 16 转成像素视差；根据原始 matcher 无效规则保存 mask。
4. 用 `Z_m = focal_px * baseline_mm / (disp_px + doffs) / 1000` 转米。PFM 按字节序及行序读取，不乘 scale 绝对值。
5. 对 GT 有效且预测有效的交集求视差 MAE，同时报告预测对全部 GT 有效像素的覆盖率，避免只保留容易像素造成误导。

## 输入与运行

先按 [数据说明](../../data/README.md) 准备 `data/middlebury/trainingQ/` 和下载清单。在 CPU 环境中：

```bash
python scripts/check_stereo_protocol.py
python scripts/prepare_middlebury.py
python scripts/stereo_baseline.py --scene Adirondack --output outputs/stereo_single_review
python scripts/stereo_baseline.py --output outputs/stereo_reproduction --repeats 3
```

输出目录必须是新的；原始已确认运行是 `outputs/stereo_baseline_v1/`。脚本和各场景配置已固定，见 [代码索引](../../../scripts/README.md)。双目真值、视差和深度保留浮点，展示图只用于观察。

## 产物与结论

Git 中保存 [结果目录](../../../results/part1a-stereo/README.md)：汇总、15 行指标、环境、逐场景 config/metrics、overview。大体积场景输出保留在原实验目录。

| 汇总方式 | MAE (px) | 有效覆盖率 |
|---|---:|---:|
| 场景等权，主结果 | 1.974327 | 0.759808 |
| 有效像素加权，补充 | 1.838964 | 0.764342 |

场景等权 matcher.compute 平均 25.85 ms，仅 CPU 匹配，不包含读取、转换、保存。环境记录可能在设置线程前显示默认 8 线程，实际 matcher 前已固定为 1；不与单目 GPU 时间作直接优劣结论。

## 验收与后续

- [x] 15 场景齐全；单位、PFM、无效规则、聚合方式明确。
- [x] 同时给出 MAE 和覆盖率，场景配置可追溯。
- [x] CPU 几何与掩码检查存在；原错误 PFM scale 结果排除于正式结果。
- [ ] 报告整理：选有代表性的遮挡、低纹理、边界失败例，写清传统方法的局限。

不为使分数更好而替换已有主表；若开展额外对照，放新目录，清楚标注参数和用途。下一正式部分见 [Part 1-B](../part1b-framewise/README.md)。
