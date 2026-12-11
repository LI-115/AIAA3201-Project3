# 2026-12-11 · 最终提交版报告与仓库整理

- Codex 执行，作者校阅待进行。
- 2026-12-11，Asia/Shanghai。
- 本地工作分支 `docs/final-report-draft`，远端提交版 `submission/project3-final`。

## 目标和改动

按用户确认修改报告四项。Part 3 说明借鉴课程全局尺度校准方向并结合 MoGe-3 残余误差做模型选型、候选比较和留出评估。效率表标注 480×640 RGB 与 level 9（3,600 tokens），保留各模型的计时与精度差异。微调图 5、6 和第 6 页排版，结论补充逐图校准在新留出场景上的验证方向。根 README 更新提交版入口、最终测试数字和复现索引；同步 LaTeX、PDF、脚本及紧凑证据。

## 输入与关键命令

复用原测试、效率和应用证据，未执行模型推理或更改冻结文件。按 [报告说明](../reports/final/README.md) 用 `latexmk -pdf` 编译，并用 `pdfinfo`、`pdftoppm -r 110 -png` 和 PDFKit 检查成稿。用 `git diff --check` 和 `python3 scripts/verify_repository.py` 检查待提交工作。GitHub 同步走单独提交分支，保留远端 main 历史。

## 证据与核验

检查七页总览和成本表、结论所在页面。正文六页，参考文献独立一页。摘要链接直接指向提交分支。演示 ZIP 继续保留在本机原路径，完整预测、数据、模型权重和本机连接信息不进入 Git。

## 结论、限制与下一步

课设实验及提交成稿已整理。由仓库所有者确认公开可见性和 Canvas 提交要求。
