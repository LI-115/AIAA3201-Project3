# 2026-11-16 · 队友中文导读与PDF

- 执行者 / GitHub账号：Codex辅助LI-115；未分配A/B人员。
- AI辅助工具与人工复核：PDF技能、ReportLab、Poppler渲染、pypdf结构/字体/文字检查，Codex逐页视觉查看；未增加人类科研复核记录。
- 任务ID / 分支 / commit：队友阅读材料 / docs/teammate-guide / 起点0d1cd66755869d22e778608bf861e069c9429b27；本次提交见Git。
- 工作开始/结束与时区：2026-11-16，Asia/Shanghai；PDF创建时间、提交及CI时间可查文件/导出记录/Git。

## 目标和改动

用户要求把之前解释做成队友便于阅读的材料。提供可直接转发的6页中文PDF及同源Markdown，包含实验地图、几何例子、NYU评价、视频对照、已完成诊断和常见误区。新增构建器与导出证据；README、STATUS、AI_HANDOFF、协作/报告入口与日志同步。保留PPT工作和已有各阶段材料，不重做PPT或科研实验。

## 输入与关键命令

以已有项目README/归档JSON/CSV为数值依据，采用双目Adirondack、NYU开发图0003、同源视频35帧和固定诊断案例0722共4张原PNG。原图未修改，仅比例排版；原图中的单图指标明确区分于汇总值。帧数按用户转述老师min(N,100)规则，70帧不补帧；视频反馈限定于一名用户/本片段主观观察；诊断不写成已验证改进收益。

PDF技能的create marker在首次作者操作前成功执行一次。复用捆绑ReportLab/Pillow/pypdf，未新安装包。实际导出/渲染命令（机器路径参数脱敏）：

```bash
"$GUIDE_PYTHON" docs/team_guide/build_pdf.py --font "$GUIDE_CJK_FONT" \
  --output output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf
pdftoppm -r 110 -png output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf "$GUIDE_QA_PREFIX"
pdfinfo output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf
```

## 证据与核验

- 构建PASS：6页A4；14处Stereo/NYU/视频数值按归档自动核对；pypdf重开后数值均可提取。页面标题、中文和公式均可提取。
- 逐页查看6张最终PNG：未见缺字、截断、表格溢出、重叠；页眉/页码/图注清晰。Poppler有Fontconfig配置提示，但使用嵌入字体渲染成功；字体结构另行确认。
- 系统无pdffonts，改用pypdf字体描述符核验：3个ArialUnicodeMS子集有嵌入字体流与ToUnicode，Latin标准字体不承载中文。没有为此改全局字体配置。
- [导出记录](../docs/team_guide/guide_manifest.json)保存源稿/构建器/PDF及4张素材SHA、基础证据提交与检查范围。PDF约2.85MB，仅包含教学图文，无完整预测/数据/视频。
- 本轮未重跑模型、GT评价、搜索、消融或新测试；原14冻结脚本及46历史JSON保持不变。

## 结论、限制与下一步

导读可离线阅读并直接转发，源稿方便GitHub内更新；私有证据链接需仓库访问权限，不影响PDF核心图文。导读不是Canvas最新要求或正式报告，不把图片外观当作GT精度证明。

下一位可让队友按6页讨论，反馈不清楚的术语；修改时从Markdown重新导出/逐页检查。科研仍停在T04，中期PPT审阅、署名、录制及提交沿用既有待办，不自动进入T05/T06。

## 最终文件检查

GUIDE_QA_OK：6页文字均在页面边界内；源稿/构建器/PDF/4素材SHA一致，超链接无本机私有路径；中文字体流和ToUnicode核验通过。仓库检查PASS：290候选文件、453本地链接、14冻结脚本和46历史JSON不变；`git diff --check`通过。检查限于文档与既有归档一致性，没有新增模型/GT或视频动态评价。

PDF由ReportLab产生的可打印数据流被Git初始识别为文本，已保留.gitattributes原有CSV/PNG/换行规则，并追加PDF binary规则禁用行尾转换/文本合并，避免跨平台检出改变文件字节；PDF原SHA保持不变。
