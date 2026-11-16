# 导读构建与证据范围

[README](README.md)是中文内容源，含6个手动分页段。`build_pdf.py`只读取该源稿、归档数字与4张已有图片，按A4导出；不运行模型、不读取数据全集、不计算新指标。PDF位于仓库 `output/pdf/`，不是保存完整实验媒体的忽略目录outputs。

## 复建

需要Python的reportlab、Pillow和pypdf，以及有嵌入许可、覆盖中文的TrueType字体。实际使用Codex捆绑Python，无新增环境安装；机器字体路径只记录在LOCAL_CONTEXT。

```bash
"$GUIDE_PYTHON" docs/team_guide/build_pdf.py \
  --font "$GUIDE_CJK_FONT" \
  --output output/pdf/AIAA3201_Project3_Teammate_Guide_zh_recheck.pdf
pdftoppm -r 110 -png output/pdf/AIAA3201_Project3_Teammate_Guide_zh_recheck.pdf "$GUIDE_QA_PREFIX"
```

使用新输出文件名，保留旧导出；输出必须在仓库内。构建器支持本源稿使用的标题、段落、表格、链接、图片和formula块，不是通用Markdown转换器。字体不随仓库分发；PDF包含其中文子集，接收者可直接阅读。

## 实际检查

- 6页A4，全部渲染页已查看，未见缺字、重叠、截断或表格溢出。
- 14处基线/视频显示数值自动按归档检查；诊断统计与其README/区域表核对。图片按原文件复用，仅按比例放置，素材SHA见[记录](guide_manifest.json)。
- pypdf重开文件并提取全部页面文字，14处数值可提取；字体描述符确认3个ArialUnicodeMS子集均嵌入且有ToUnicode映射。
- PDF证据链接指向基础提交0d1cd66755869d22e778608bf861e069c9429b27，需私有仓库访问权限。核心图文已嵌入PDF，不依赖在线阅读。
- 源稿/构建脚本/PDF与图像SHA在guide_manifest.json；之后修改内容须重新导出并做页面检查。字段visual_qa表示Codex逐页视觉检查，不是对实验结果新增人类研究复核。

导读截至2026-11-16已归档状态：Part1/2四项基线、一次用户主观视频反馈和dev795诊断已完成。T05/T06、录音/成片/提交仍未实施，本文不改变其状态。
