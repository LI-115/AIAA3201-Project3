# 2026-11-20 · Direction C：局部细化选参和最终评价

- 执行者 / GitHub账号：Codex 本机执行，未绑定 A/B 成员。
- AI辅助工具与人工复核：Codex 实现、运行、独立核对 CSV 及查看两张开发预览；暂无人工复核。
- 任务ID / 分支 / commit：T05 / `feat/nyu-edge-pilot`；从干净 `main` 065eae4 接手。复用 T05 分支并快进至该主分支版本，保留先前初试；本轮修改留在本地，未提交或推送。
- 日期与时区：2026-11-20 Asia/Shanghai；开发样本处理与预览约 00:20:10–00:21:18，测试样本处理约 00:24:58–00:25:35，均不含前置输入哈希及后续审计。

## 目标和改动

用户确认 Direction C。在两个新脚本中实现和评价预测边缘掩码，局部无引导与 RGB 引导共享掩码。工作范围为新 runner、配置/冻结、开发/测试精简结果和项目文档；冻结基线、原始预测和历史初试保持不变。配置在开发运行前写入。三档阈值通过开发规则，按全图 AbsRel 选 0.05 m。测试入口在打开新测试预测或样本前验证 [冻结记录](../assets/diagnostics/nyu_local_edge_freeze_20261120.json)绑定的 13 个文件和参数。测试后不回调。

## 输入与关键命令

实际资产为原位 NYU 正确副本及 splits、原位冻结 dev795/test654 预测和 Python 3.12.6 本地 CPU 环境，macOS arm64。原位置见忽略 LOCAL_CONTEXT；无 SSH、GPU、重训或模型重跑。开发和测试均保留既有 NYU 协议、顺序及有效 GT 支持；数据与基线运行文件 SHA 严格核对。

```bash
MPLCONFIGDIR="$PROJECT3_PLOT_CACHE" "$PROJECT3_DIAG_PYTHON" scripts/evaluate_nyu_local_edges.py \
  --dev-run "$PROJECT3_EXISTING_DEV_RUN" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" --output outputs/nyu_dev795_local_edge_20261120
# 创建冻结记录后才运行：
"$PROJECT3_DIAG_PYTHON" scripts/evaluate_nyu_frozen_local_edges.py \
  --test-run "$PROJECT3_EXISTING_TEST_RUN" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" --output outputs/nyu_test654_local_edge_20261120
"$PROJECT3_DIAG_PYTHON" scripts/check_nyu_protocol.py
"$PROJECT3_DIAG_PYTHON" scripts/check_nyu_diagnostics.py
"$PROJECT3_DIAG_PYTHON" scripts/verify_repository.py
git diff --check
```

## 证据与核验

[dev795 开发实验](../results/part3-improvement/dev795_local_edge_20261120/README.md)含 5,565 行指标、2,385 行掩码覆盖；[test654 评价](../results/part3-improvement/test654_local_edge_20261120/README.md)含 1,962 行指标。两次运行原始预测逐图三项指标与既有 CSV 最大差异为 0。独立复核各方法的有效支持、50 个全图和区域均值、掩码覆盖、归档逐字节匹配、代码和冻结哈希以及 dev/test 不重叠。合成阶跃验证水平/垂直端点、半径和掩码外原样输出；固定 NYU 协议及诊断契约检查通过。两张开发预览留首次运行输出目录。

测试全图 AbsRel −0.07465%、边界带 −0.42492%、带外 +0.00985%（相对变化）；δ1 +0.00925 个百分点。普通平滑有略低 RMSE。RGB 引导的本地 CPU 后处理中位数 19.83 ms/图；不含读取、模型和评价。没有验证统计置信度或其他数据上的泛化。

仓库核验通过：337 个候选文件、607 个本地链接、14 个冻结脚本和 46 个历史证据哈希，双目及 NYU 基线精简表一致；`git diff --check` 通过。此仓库检查不重新读取完整数据或运行模型。

## 结论、限制与下一步

完成 T05：冻结方法有小幅边界和整体收益，但测试带外略退化。保留对照及数值，不按测试调整。T06 未做；下一位用固定开发案例将同样焦点、虚化参数接入原始和冻结深度，检查轮廓处漏糊与光晕，作为应用对照而非新一次选参。
