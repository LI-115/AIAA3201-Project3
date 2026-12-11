# 2026-12-10 · MoGe-3 拟合集续算信号实验

- 执行与复核为 Codex，人工复核待进行。
- 分支 `docs/final-report-draft`。改动保留在本地。
- 记录日期 2026-12-10，Asia/Shanghai。

## 目标与改动

依用户确认，在显存恢复后运行登记的 NYU 拟合集。用第一步内部 log-z 更新的第 90 百分位分数，预测另外两步是否降低误差，比较固定一步、固定三步和等预算随机分配。新增从逐图表独立核算汇总的入口。

## 输入与关键命令

启动前 RTX A6000 空闲约 38 GiB，利用率 0%，仍有其他驻留进程。复用 FP32、分辨率级别 9、PyTorch 2.9.1+cu128、已固定的 MoGe-3 源码和权重。关闭 FlexGEMM 自动调参与缓存。使用 CPU 已核验的 623 张拟合名单，固定一步与三步分别调用官方推理。逐图记录不含完整深度图。

运行命令及环境设置见[拟合集执行入口](../docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#623-张拟合集执行入口)。服务器在同一输出锁下逐图写入记录，传输只接受完整的 623 个文件。用本地 `scripts/analyze_moge3_fit_scores.py` 生成逐图 CSV 和 JSON 摘要，再使用 `scripts/audit_moge3_fit_analysis.py --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json --analysis "$MOGE3_ANALYSIS"` 重算汇总分析。172 张确认集和 test654 未运行。

## 证据与核验

GPU 成功退出，保存 623/623 条记录。传回全部记录，并从归档逐图表独立复算固定步数均值、Spearman、AUC、阈值、等预算随机与真值参考，全部通过。固定一步的全图与带内 AbsRel 分别为 0.095378 和 0.124396，固定三步分别为 0.095738 和 0.124748。三个门槛均未优于等预算随机，固定一步也同时优于三个门槛的两项精度指标。留出集未运行。[结果、分析范围与原始表](../results/part3-improvement/moge3_fit623_20261210/README.md)

## 结论、限制与下一步

拟合集研究问题已答复。此分数的边界收益 AUC 为 0.524，未选阈值。结束本候选流程，并将固定一步作为当前效率对照。只归档逐图分数和误差，像素级预测没有保存。仓库一致性检查、Python 编译与 `git diff --check` 通过。
