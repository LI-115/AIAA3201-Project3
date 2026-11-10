# UniDepthV2 / NYU 完整基线

流程见 [Part 2-A](../../docs/parts/part2a-nyu/README.md)。GPU在原服务器运行，完整预测已传回本地逐张独立重算；Git只保留紧凑证据。

| 划分 / 原运行ID | 图数 | AbsRel | RMSE(m) | δ1 |
|---|---:|---:|---:|---:|
| dev / unidepth_dev795_20261110T072104Z | 795 | 0.11794486779972206 | 0.4303729397131201 | 0.8841730783020977 |
| test / unidepth_test654_20261110T072238Z | 654 | 0.11453956481531853 | 0.39883948509610856 | 0.8922925037482797 |

每个子目录包含summary、per_image_metrics.csv、3张RGB/GT/预测/误差预览。原始未裁剪预测 `pred_depths.npy` 不进入Git：dev976,896,128字节、test803,635,328字节。每个summary的indices保持对应预测顺序。

## 核验链

1. [pre_test_baseline_freeze.json](pre_test_baseline_freeze.json)：测试前代码/模型/协议冻结。
2. [development_numeric_audit.json](development_numeric_audit.json)：795开发图逐张重算通过。
3. [test_numeric_audit.json](test_numeric_audit.json)：654测试图逐张重算通过。
4. [development_consistency.json](development_consistency.json)：全开发集前20张与早期20张一致。
5. [completed_baseline.json](completed_baseline.json)：最终完成/证据汇总。

`development_consistency.json`生成于测试文件传输完成之前，其中“尚未定位测试文件”的字段是当时状态；后来全测试审计与completed_baseline已确认完整性，不能把早期字段当成当前阻塞。原文件保留以呈现核验顺序。

CSV和summary匹配；独立公式差约1e-14级。模型保存原始米制预测，评价才裁剪；未做GT尺度对齐。协议详见方法README，不能只复制表格省略crop与逐图平均。

## 性能及限制

RTX A6000；官方FP16 autocast/FP32参数；实际输入1×3×490×644。平均infer耗时dev33.55ms、test33.73ms；峰值allocated0.4753GiB、reserved0.5898GiB。性能范围不包括模型加载、I/O、指标或保存，未独立核实同期GPU占用。不将CPU/GPU及不同输入的数字作直接公平排名。

## 后续使用

开发诊断读取dev完整预测和GT；测试只供冻结后的最终评价和分析。三张测试预览保留作为已有完成证据，不因它们暴露就允许测试驱动选参。新方法使用新输出目录和独立冻结/审计记录。
