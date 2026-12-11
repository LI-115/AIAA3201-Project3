# 2026-12-11 · 冻结单倍率效率对照

- Codex 执行、复核和更新报告，人工审阅待进行。
- 本地分支 `docs/final-report-draft`。
- 2026-12-11，Asia/Shanghai。

## 实验口径和实际改动

复用已登记的 20 张 NYU 拟合集开发图与官方 MoGe-3 ViT-L 固定 1 步设置，FP32、单图批量、分辨率级别 9（3,600 tokens）、480×640 RGB。对照为原始推理和加冻结单倍率的推理，后者在 GPU 上对浮点深度裁剪、乘以 1.0557867451445566、再次裁剪。只额外分配输出张量，保留原深度。固定相同环境和 FlexGEMM 设置。启动时共享 A6000 利用率 0%、可用显存约 38 GiB，有两个驻留进程。

每图两组分别预热一次，之后每图六对交错测量，按图和重复编号轮换执行顺序。同步墙钟包含 RGB 预处理、主机到 GPU 传输、官方推理、校准（对应组）和深度回传，排除文件加载、模型加载和指标评价。每次前向重新设置峰值统计，报告 PyTorch 峰值已分配显存。另从同一 GPU 深度张量重复只执行校准，报告 CUDA 事件时间与分配增量。此纯算子路径不是端到端时间。

## 复现命令

在已归档的独立 Linux CUDA 环境中执行，复用相同的 `FLEX_GEMM_AUTOTUNE_MODE=never`、`FLEX_GEMM_USE_AUTOTUNE_CACHE=0` 和 `FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE=0` 设置。

```bash
python3 scripts/benchmark_moge3_single_scale.py --data "$NYU_DATA" \
  --manifest "$FIT_MANIFEST" --source "$MOGE3_SOURCE" \
  --checkpoint "$MOGE3_WEIGHTS" --freeze "$CALIBRATION_FREEZE" --output "$BENCHMARK_JSON"
```

输入只读取登记的开发 RGB；模型计时不读真值。test654 保持原样。

## 结果、复核和接续

120 对计时全部完成。原始/校准的平均墙钟为 443.00/440.05 ms，中位数 437.53/438.04 ms，配对均值差 −2.96 ms 的图像重采样区间跨零。两组峰值已分配显存相同，为 2.485 GiB。独立 CUDA 事件测试测得校准 34.49 微秒，额外峰值分配 1.25 MiB。重新核对全部图像的配对顺序、均值、P50、峰值显存、脚本和冻结文件哈希。将表格与共享 GPU 的解释写入报告，重编译、渲染和检查 7 页 PDF。仓库检查和 `git diff --check` 通过。[完整原始计时和复算范围](../results/part3-improvement/moge3_calibration_efficiency_20261211/README.md)

已补齐效率对照。下一阶段可直接整理演示包，冻结精度报告使用既有 test654 一次性结果。
