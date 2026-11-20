# 2026-11-20 · 同焦点背景虚化对照

- 执行者 / GitHub账号：Codex 本地 CPU 执行；不绑定 A/B。
- AI辅助工具与人工复核：Codex 实现、执行、检查三张对照图并重算 PNG 差值，无人工复核。
- 任务ID / 分支 / commit：T06 / `feat/nyu-edge-pilot`，基于 065eae4；接续未提交的 T05 结果，本轮未提交或推送。
- 时间：2026-11-20 Asia/Shanghai；样本渲染及图表约 02:13:10–02:13:11，另有输入校验及记录整理。

## 目标和改动

用户要求相同焦点及虚化参数比较原始与细化深度。由既有诊断预选餐厅 #1426、浴室 #0722 和最差案例 #0458 的玻璃入口，先写定焦点与放大区域，再渲染。新增独立[入口](../scripts/depth_application.py)、[配置](../assets/diagnostics/dev_background_blur_20261120.json)、[精简证据](../results/application/background_blur_20261120/README.md)，更新状态、应用说明、报告入口和交接。原 T05 代码、权重、实验数组和结果保持不动。

## 输入与关键命令

复用原位 NYU redownload、官方 splits、冻结 dev795 浮点预测和 Python 3.12.6 本地 CPU 环境。运行入口检查数据、预测和 Direction C 冻结文件 SHA。只读取三个开发 RGB 行；无 GT 深度、测试样本、GPU 或推理。

```bash
MPLCONFIGDIR="$PROJECT3_PLOT_CACHE" "$PROJECT3_DIAG_PYTHON" scripts/depth_application.py \
  --dev-run "$PROJECT3_EXISTING_DEV_RUN" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" --output outputs/nyu_dev_background_blur_20261120
"$PROJECT3_DIAG_PYTHON" scripts/verify_repository.py
git diff --check
```

焦平面取原预测在固定 9×9 焦点块的中位数，同一案例两版共用。保留前景，焦平面后 0.10 m 开始混合到 σ 8 px 的预模糊图，过渡宽度 1.20 m。只在计算权重时更换使用的深度。展示差值色标 0–16，两版图像和差值统计不受差值色标饱和影响。

## 证据与核验

`BACKGROUND_BLUR_OK`：三对案例，12 张 PNG，汇总与配置齐全；案例、坐标及焦平面取法见[汇总](../results/application/background_blur_20261120/summary.json)。同输入、同渲染参数；检查掩码外 RGB 完全相同。合成验证近景原样、过渡中点、远景模糊及焦点取值。独立复核从输出 PNG 重算所有已报告差值、匹配三张 RGB 的像素哈希、12 张文件的哈希、尺寸和开发索引，并核对运行记录的脚本、配置和冻结哈希。

任一颜色通道差值 ≥2/255 的整图像素占比分别为 0.925%、0.396% 和 2.042%。这是差异量，不是质量或人眼可见度指标。实际看过三张对照：椅背、门框及叶片边缘局部变化，整图接近，#0458 仍有细叶漏糊和边缘混色。

入库汇总与本地运行汇总逐字节相同。仓库核验通过（342 个文件、627 个本地链接、14 个冻结脚本及 46 个历史证据哈希），`git diff --check` 通过。

## 结论、限制与下一步

T06 实现和同设置对照完成。原尺寸和带放大的 PNG 全部留在忽略的 `outputs/nyu_dev_background_blur_20261120/`，精简汇总在结果索引。不凭局部差值宣布整体视觉改善。下一位从 `nyu_1426_comparison.png` 与 `nyu_0458_comparison.png` 选择报告图，引用固定设置并在最终材料中保留困难例。
