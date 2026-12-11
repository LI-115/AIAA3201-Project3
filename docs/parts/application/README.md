# 深度应用：同焦点背景虚化

[MoGe-3 固定一步与冻结单倍率的同焦点虚化](../../../results/application/moge3_calibration_blur_20261210/README.md)已完成，沿用原案例及渲染参数，已更新最终报告。

**已实现并渲染三个 NYU 开发案例。** [设置、结果与失败例](../../../results/application/background_blur_20261120/README.md)。复用同一 RGB 和固定的虚化设置，比对原始 UniDepthV2 深度与冻结的局部 RGB 引导细化深度。

## 渲染方法

每张图选定一个焦点像素，取其附近原始深度的中位数作为两版共用焦平面。焦平面后 0.10 m 以内保持清晰，再用 1.20 m 平滑过渡，将 RGB 混合到同一张 σ=8 px 的高斯模糊图。只替换决定混合权重的深度，放大区域和差值色标同样共享。焦平面的单位是米，σ 为图像像素。本方法是简易深度效果，不模拟镜头光学或补全遮挡后的背景。

## 复现

使用原位 CPU 环境、正确 NYU 数据/划分和原始 dev795 预测；本机路径见忽略的 LOCAL_CONTEXT，参数见[配置](../../../assets/diagnostics/dev_background_blur_20261120.json)。命令从仓库根目录运行，输出目录要是新的：

```bash
MPLCONFIGDIR="$PROJECT3_PLOT_CACHE" "$PROJECT3_DIAG_PYTHON" scripts/depth_application.py \
  --dev-run "$PROJECT3_EXISTING_DEV_RUN" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" --output outputs/nyu_dev_background_blur_20261120
```

[脚本](../../../scripts/depth_application.py)验证数据和冻结文件 SHA；只读取三个开发 RGB 样本，不读取 GT 深度或测试样本。每个案例提供原尺寸 PNG、同区域放大、差值图；另有数值汇总与输出哈希。详见[工作日志](../../../worklogs/2026-11-20-background-blur.md)。

## 完成标准

- [x] 从 RGB + 深度到结果可用一条命令复现。
- [x] 同一案例两版严格固定输入、焦点和虚化参数。
- [x] 检查餐厅、浴室及玻璃入口困难例；整图视觉差异小，细边缘混色仍存在。
- [ ] 将已有对比图和参数纳入最终报告及提交压缩包。
