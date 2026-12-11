# 2026-12-10 · 更新最终报告 Part 3

- Codex 写作、渲染与复核，人工审阅待进行。
- 分支 `docs/final-report-draft`，本轮保留本地。
- 2026-12-10，Asia/Shanghai。

## 改动及证据

正式 Part 3 采用单倍率校准。将同图基线选择、五折拟合、623 张拟合与 172 张按场景留出确认、参数冻结、确认集选择依据、test654 完整对照及场景重采样区间写入英文报告。同步更新摘要、标题、流程图和结论。历史 UniDepthV2 引导滤波仅用于说明此前虚化演示。新增拟合集三类困难图的可复现校准对照，读取已核验的 452、164、740 浮点预测及对应 RGB 和 filled GT。未执行新模型推理或更改冻结参数。[报告与构建入口](../reports/final/README.md)

## 验证

执行 `latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=../../outputs/final-report-build main.tex`，并用 `pdftoppm -r 110 -png` 渲染最终 PDF。检查全部 7 页及放大的 Part 3 和参考文献，版面无越栏或未定义引用。参考文献与结论共享第 7 页。提取 PDF 文本，将单倍率、确认数据量和测试表数字与归档结果对照。校验仓库链接与冻结证据，执行 `git diff --check`。

## 尚待工作

最终单倍率 test654 已完成。最值得补的内容是用冻结 MoGe-3 重新生成同焦点虚化图，保持渲染参数固定，并补同硬件原始/加校准的配对耗时与峰值显存。课程交付另需要视频和应用打包、作者校阅及 Canvas 和仓库公开状态核对。
