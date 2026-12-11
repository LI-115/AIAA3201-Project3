# 2026-12-11 · 最终报告 Part 3 选型与贡献说明

- 执行者为 Codex。未记录人工复核。
- 分支为 docs/final-report-draft，本轮未提交。
- 工作日期为 2026-12-11（Asia/Shanghai），起止时间未记录。

## 目标和改动

更新[报告 Part 3 源稿](../reports/final/main.tex)和[编译 PDF](../output/pdf/AIAA3201_Project3_Final_Report_Draft.pdf)。说明 MoGe-3 是三模型开发对照中表现最好的模型，固定一步是开发阶段选择的推理配置。本组实施的是对冻结模型输出的尺度校准，采用课程方向 B，比较两种候选后选定单倍率。正文解释 14.19% 是同一批 654 张原始 MoGe-3 预测配对比较中，以未校准的图像等权平均 AbsRel 为分母的相对降幅。同步报告说明、状态和工作索引。

## 输入与关键命令

使用[三模型同图结果](../results/part3-improvement/nyu_fit623_model_comparison_20261210/README.md)、[冻结证据](../assets/diagnostics/moge3_calibration_freeze_20261210.json)和 [test654 逐图表](../results/part3-improvement/moge3_single_scale_test654_20261210/per_image.csv)。从 `reports/final` 执行 `latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=../../outputs/final-report-part3-wording-20261211 main.tex`。执行 `pdfinfo`、`pdftoppm -r 110 -png`，用 Swift PDFKit 提取文本。以 Python 标准库从 CSV 重新计算全图 AbsRel 均值和配对改善图数。

## 证据与核验

- 原始与校准均值分别为 0.091171512 和 0.078231171，按未四舍五入均值所得降幅约为 14.1934%，与表 3 的 14.19% 一致。全图改善 429 张。
- PDF 共七页，正文结尾和参考文献共享第七页。检查了七页渲染总览和第 4、5 页的原尺寸预览，Part 3 的公式、表 2、表 3 和引用均可见。编译日志无越栏或未定义引用。
- 执行 `git diff --check` 和 `python3 scripts/verify_repository.py`，均通过。

## 结论、限制与下一步

本轮只修改了报告和相关说明，使用现有档案复核，没有重新推理、拟合或运行 test654。可从更新后的 PDF 开始作者校阅，Canvas 提交仍待。
