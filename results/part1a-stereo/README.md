# StereoSGBM 结果

对应 [Part 1-A流程](../../docs/parts/part1a-stereo/README.md)，原运行ID `stereo_baseline_v1`，15个trainingQ场景。

- [summary.json](summary.json)：场景等权MAE 1.9743271652354983 px，coverage 0.7598080079388916；加权结果和评价规则。
- [metrics.csv](metrics.csv)：各场景MAE、覆盖率、有效像素、误差和、尺寸、搜索范围、计时。
- [environment.json](environment.json)：环境；实际matcher之前脚本固定1线程。
- `scenes/<scene>/config.json`、`metrics.json`：逐场景配置和数值。
- [overview.png](overview.png)：预览；完整浮点视差/深度、掩码保留原目录。

MAE在预测/GT有效交集求，coverage分母为全部GT有效像素。CPU matcher平均25.85ms，不含I/O和转换。不能把排除的错误PFM版本混入主表。

![15场景总览](overview.png)
