# Part 2-A：UniDepthV2 / NYU 米制深度基线

状态：**795 开发图和 654 测试图已全部完成、传回并独立重算通过**。本部分使用官方冻结模型，不训练；后续 AI 不应默认重跑此基线。

## 已完成流程

数据损坏诊断 → 官方重下载及全量读取 → 服务器哈希 → 单开发图 → 20 开发图与实现审查 → 冻结模型/协议 → 795 开发图 → 654 测试图 → 下载完整浮点输出 → 本地逐图独立重算、CSV/summary 对照及预览检查。

| 固定项 | 版本 |
|---|---|
| 模型 | `lpiccinelli/unidepth-v2-vits14` |
| 上游代码 | `8d8cfe4c7ee15297099983607febf0d4f32eb3d6` |
| 模型 revision | `038c238f06c87b6c2f5b3749fd51fbf442b1f218` |
| 推理入口 | 官方 `infer(rgb)`，不输入 GT 内参 |
| 数值 | FP32 参数，官方 CUDA FP16 autocast；TF32 关闭 |
| 设备/网络输入 | RTX A6000；实际 `1×3×490×644` |
| 输出 | `480×640` float32 原始米制深度 |

完整哈希见 [资产清单](../../../assets/README.md)；脚本 `unidepth_nyu_eval.py` 和 `nyu_protocol.py` 已按字节冻结。环境和数据准备见 [setup](../../setup/README.md)、[data](../../data/README.md)。

## 冻结的评价协议

- 官方 trainNdxs 795 张作开发、testNdxs 654 张作最终测试；保持原顺序，MATLAB 下标减一。
- HDF5 filled `depths` 为米，按正确轴序转换；RGB-only 推理。
- Python crop `[45:471, 41:601]`，有效 GT `[0.001,10] m`，预测裁剪至同范围。
- 对非有限预测报错，不通过筛除失败像素改善结果。
- 不做 GT median/scale 对齐。AbsRel、RMSE、δ1 逐图计算后等权平均。
- 原始预测保存时不裁剪；展示色图不能代替浮点预测。

## 可复现命令（需要明确的重跑理由）

资产和数据已准备，在服务器根目录执行；输出目录使用新名字：

```bash
envs/unidepth/bin/python scripts/check_nyu_protocol.py
envs/unidepth/bin/python scripts/unidepth_nyu_eval.py --split smoke --output outputs/unidepth_smoke_reproduction
envs/unidepth/bin/python scripts/unidepth_nyu_eval.py --split dev --output outputs/unidepth_dev795_reproduction
envs/unidepth/bin/python scripts/unidepth_nyu_eval.py --split test --output outputs/unidepth_test654_reproduction
```

日常诊断直接读取已有 dev 预测即可。`--limit` 是调试子集，不能据此宣称完整划分完成。环境不能移动：UniDepth 的 venv 依赖父 framewise 环境。

完整数值复核需要本地数据、预测、对应 summary/CSV 及隐藏 bundle 清单：

```bash
python scripts/audit_nyu_results.py \
  --runs outputs/server_results/unidepth_dev795_20261110T072104Z outputs/server_results/unidepth_test654_20261110T072238Z \
  --data data/nyu/nyu_depth_v2_labeled_redownload.mat \
  --splits data/nyu/splits.mat --report outputs/nyu_numeric_review.json
```

这一步 CPU 可完成；Git 中的紧凑表格检查只验证已归档证据的一致性，不等于重新读取完整预测。

## 结果与限制

| 划分 | AbsRel ↓ | RMSE (m) ↓ | δ1 ↑ |
|---|---:|---:|---:|
| dev795 | 0.117944868 | 0.430372940 | 0.884173078 |
| test654 | 0.114539565 | 0.398839485 | 0.892292504 |

dev/test 记录 `infer()` 平均约 33.55/33.73 ms/图，峰值 allocated 0.4753 GiB、reserved 0.5898 GiB。时间不含模型加载、I/O、评价、保存；未独立核实同期 GPU 占用。详见 [汇总与审计](../../../results/part2a-nyu/README.md)。

完整预测已独立按同协议重算匹配，且前 20 开发图与之前验证一致；没有声称复现官方论文完整 benchmark 分数。

## 交接与验收

- [x] 数据、代码、模型、split、协议和运行信息可追溯。
- [x] 795/654 数量及全量浮点预测完整；重算匹配。
- [x] 3 个指标及预览已归档；基线冻结记录存在。
- [ ] 报告方法与协议文字、代表性案例解释。
- [x] 仅开发集误差诊断，[区域统计/6案例](../../../results/part3-diagnostics/README.md)为Part3提供证据；用户要求中期停在诊断，尚未改进。

测试基线已知并不授权用测试误差选方法、调参数、挑组件。下一位 AI 的第一件事应是开发集诊断或独立的视频准备，见 [任务提示词](../../ai/README.md)。
