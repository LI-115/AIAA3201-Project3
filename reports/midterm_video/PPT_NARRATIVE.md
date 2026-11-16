# 中期PPT逻辑修订 · 2026-11-17

最新推荐使用[评论小修v6](PPT_REVIEW_FIXES.md)，下文保留v5交付与复建记录。

当前推荐交付：`outputs/midterm_ppt_narrative_20261117/deliverables/AIAA3201_Midterm_Story_v5.pptx`。共10页，13,375,603字节；SHA及核验范围见[清单](ppt_narrative_20261117.json)。含完整视频，依约留忽略outputs并通过对话交付；Git保留生成源码、讲稿、精简资产及交接记录。旧v2/v4及其生成入口保留。

## 叙事主线

目标 → 方法与评价问题 → 已实现基线 → 结果与诊断 → 当前局限 → 有针对性的未来验证。双目为几何基础；NYU米制精度与视频相对深度稳定性是两条并列评价线。NYU表格、案例、区域诊断连续呈现，再切换到视频。删去单独MotorcycleE画廊页，为结尾增加一页；仍保留17个真实图片对象、多面板案例和内嵌电影。

| 页 | 内容及作用 | 计划时段 |
|---|---|---|
| 1 | 署名、准确性与稳定性目标 | 00:00–00:15 |
| 2 | 方法、输入输出和两条评价问题 | 00:15–00:40 |
| 3 | StereoSGBM几何基础及15场景结果 | 00:40–01:05 |
| 4 | UniDepthV2冻结dev/test基线和中位开发例图 | 01:05–01:35 |
| 5 | 开发案例差异，引出诊断需要 | 01:35–01:55 |
| 6 | dev795距离/跳变带统计 | 01:55–02:20 |
| 7 | 局部及大范围错误案例 | 02:20–02:40 |
| 8 | DAV2/VDA同源70帧稳定性展示 | 02:40–03:25 |
| 9 | 当前局限、证据及尚未解决的问题 | 03:25–04:00 |
| 10 | 优先候选、对照/消融/冻结后评价 | 04:00–04:40 |

[英文讲稿](NARRATION_STORY_EN.md)已写入10页备注，约589词（正则词计数，连字符词合并），计划280秒；最后75秒专门讨论局限与未来方向。实际录制时长未验证，尚无录音、成片或Canvas提交。

## 结尾如何衔接

第9页列出四项限制：局部边界错误、边界之外仍有大部分已有误差、视频仅一段且无深度GT、改进/消融/应用尚未实施。跳变带的20%为已有image-equal AbsRel贡献，不是任何未来增益的保证。

第10页保留一个优先候选：RGB引导局部边界细化。未来只在dev795比较原基线、普通平滑与引导细化，去掉RGB引导作为机制对照，同时检查整体/边界/非边界误差及开销和失败案例；冻结后才完整test654评价和固定设置背景虚化演示。BMX/tennis仅列为以后可选定性压力测试，因无米制深度标签，不写成另一监督训练集。全部为尚未执行的计划，T04停点保持。

## 复建与验证

先按[原复建说明](PPT_DRAFT.md)载入Presentations技能/捆绑依赖和媒体；本轮逐字节复用v4的`build/media`，电影SHA保持一致。在Artifact Session回调内调用：

```js
var builder = await import('file://' + repo + '/reports/midterm_video/build_ppt_narrative.mjs');
await artifactSession.run(async ({presentation}) => {
  nodeRepl.write(await builder.buildNarrative(presentation, {fs, repo, buildDir}));
}, {artifactType:'presentation'});
```

`buildDir`为独立`outputs/midterm_ppt_narrative_20261117/build`，已有`media`与`previews`目录。其余变量取本机实际捆绑路径，不写入共享文档。

```bash
"$RUNTIME_NODE" reports/midterm_video/export_ppt_proto.mjs --proto "$BUILD/presentation.proto.json" --output "$BUILD/base.pptx" --runtime-node-modules "$RUNTIME_NODE_MODULES"
python reports/midterm_video/embed_ppt_narrative_video.py --input "$BUILD/base.pptx" --movie "$BUILD/media/depth_comparison_normal_then_quarter.mp4" --output "$BUILD/movie.pptx"
"$RUNTIME_NODE" reports/midterm_video/finalize_ppt_narrative.mjs --workspace "$TASK_OUTPUT" --candidate "$BUILD/movie.pptx" --output "$DELIVERY/AIAA3201_Midterm_Story_v5.pptx" --skill-dir "$PRESENTATIONS_SKILL" --python "$RUNTIME_PYTHON" --receipt "$BUILD/validation_v5.json" --runtime-node-modules "$RUNTIME_NODE_MODULES"
```

全10页PNG逐页查看；最终v5在macOS PowerPoint打开无修复提示，第9/10页全屏可读，第8页实际观察到正常source019与0.25x/source036。包结构/布局均零问题，重新导入通过；ZIP独立核对10页、17个图像对象、4表（2/4/9/10页）、2图/2工作簿（6页）、10页备注、署名学号、电影SHA及入页delay0，无外链媒体或本机路径。未对最终全部页面重复原生排版检查，其他播放器与实际录音/时长未验证。完整收据/渲染留忽略outputs。

下一步：两位成员按新讲稿分段试讲，特别练习最后75秒；录制、导出并检查≤5分钟成片，再核对Canvas提交回执。不重跑已验收基线、不恢复T05/T06。
