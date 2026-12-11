# 2026-12-11 · Canvas 最终提交 ZIP

- Codex 执行打包与复核，人工复核待进行。
- 本地分支 `docs/final-report-draft`，本轮未提交。
- 工作日期为 2026-12-11（Asia/Shanghai）。

## 目标和改动

按用户转述的 Canvas 最终通知制作单个 ZIP。截止为 2026-12-11 23:59，通知文本未注明时区。通用通知只约定外层 ZIP。按 Project 3 专项指引，外层包含报告 PDF 和完整 `depth_results.zip`，两份源文件逐字节复制。此版本替换先前仅附 MP4 的外层包。

## 输入与关键命令

复用 [7 页最终报告](../output/pdf/AIAA3201_Project3_Final_Report_Draft.pdf) 和 [正式 70 帧比较](../results/video-comparison70/README.md)。用 Python `zipfile` 打包并解压内外两层，核对哈希。用 Pillow 验证并读取所有 PNG，用 OpenCV 解码全部视频帧，另以 `unzip -t` 验证外层。PDF 与此前经 PDFKit 验证摘要链接的版本逐字节一致。

## 证据与核验

以下是初次专项打包的证据。首页更新后，同路径 ZIP 的最新校验值见[跨栏架构图记录](2026-12-11-final-report-wide-workflow.md)。

输出 `outputs/submission/AIAA3201_Project3_Final_Submission.zip`，12,840,218 字节，SHA-256 为 `571b5bfc1ec46172b3448feed4b1f7c0c4e888653a4d159d7243f6f25a558a57`。包含 `AIAA3201_Project3_Final_Report.pdf` 和 `depth_results.zip`。解压内容与源文件一致；内层视频成功解码 70 帧，10 张 PNG 均可打开。打包时仓库为 PRIVATE。之后按用户明确授权执行 `gh repo edit --visibility public`，用 GitHub 状态回读及无凭据 HTTP 200 核验，再在未登录浏览器打开摘要链接，确认显示 Public、正确的提交分支与 README。没有重跑模型或上传到 Canvas。

## 结论、限制与下一步

Canvas 提交包已就绪。公开仓库及摘要链接均已核验。剩余步骤为上传上述单个 ZIP 到 Canvas。
