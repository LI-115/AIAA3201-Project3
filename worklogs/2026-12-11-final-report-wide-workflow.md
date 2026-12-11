# 2026-12-11 · 报告首页跨栏实验架构图

- Codex 执行，作者校阅待进行。
- 本地分支为 `docs/final-report-draft`，最终报告的远端分支为 `submission/project3-final`。
- 工作日期为 2026-12-11（Asia/Shanghai）。

## 目标和改动

在首页作者信息下方放置跨两栏的横向 TikZ 图。前三行显示 Middlebury 双目、过山车视频和 NYU 单图基线。橙色行显示 MoGe-3 固定一步、冻结单倍率及 654 张配对测试和同焦点虚化，虚线标出同一个未校准输出的对照路径。按用户确认恢复初版跨栏横图。还原源稿后重编译，七页渲染与该版本逐页一致。微调引言和效率段落长度。原有实验设置、定量结果、公开仓库摘要链接和内层 `depth_results.zip` 均保持原样。

## 输入与关键命令

修改 [LaTeX 源稿](../reports/final/main.tex)，使用 `latexmk -pdf -interaction=nonstopmode -halt-on-error` 编译。用 `pdfinfo` 检查页数、`pdftoppm -r 110 -png` 渲染七页，用 PDFKit 检查第一页图、摘要链接、指标数值及参考文献位置。通过 Python `zipfile` 重建外层包并重新解压，另外执行 `unzip -t`。

## 证据与核验

首页图和七页排版已预览，报告共七页，结论与参考文献共享第七页。编译无越栏、未定义引用或 CVPR 格式警告。重新解压核对报告和内层 ZIP 的字节，内外两层 CRC 均通过。新外层包 `outputs/submission/AIAA3201_Project3_Final_Submission.zip` 为 12,842,370 字节，SHA-256 为 `7bee64378d5d99edec91bfb51a3deb8f40839a0c410020e3f9af7d8e4049d98c`。执行 `git diff --check` 和 `python3 scripts/verify_repository.py`，均通过。

## 结论、限制与下一步

本地 [新版报告 PDF](../output/pdf/AIAA3201_Project3_Final_Report_Draft.pdf) 和 Canvas ZIP 已就绪。公开提交分支提供报告 PDF、LaTeX 和实验档案。同步目标 PDF 的 SHA-256 为 `ced61e1bab962e1633a73d1f330acb41a3eec295b64ec9b2ee30ed05df27f23e`，与最终 ZIP 内报告一致。Canvas 未上传。
