# 中期 PPT 初稿 · 2026-11-16

当前推荐：[评论小修v6](PPT_REVIEW_FIXES.md)与[新讲稿](NARRATION_REVIEW_EN.md)。下文为较早版本记录。

当前推荐使用[10页逻辑修订v5](PPT_NARRATIVE.md)。以下保留8页首版的交付与复建记录。

已生成8页英文16:9初稿，采用已有实验与dev诊断产物，按原4分40秒分镜组织。每页含英文旁白、目标时间和证据入口的演讲者备注；2张指标/方法表和2张诊断柱状图均为可编辑对象。尚未录音、导出演示成片或提交Canvas；封面未加入尚未确认的成员署名。

## 交付与查看

本机交付：`outputs/midterm_ppt_20261116/deliverables/AIAA3201_Midterm_Draft_v2.pptx`（内部播放修订后的首版可审阅草稿，9,686,881字节）。SHA、结构检查及素材来源见[ppt_draft_20261116.json](ppt_draft_20261116.json)。PPTX含完整视频，按大媒体约定留在忽略的outputs，通过本轮对话交付；Git同步生成源代码、精简素材和交接记录。

在PowerPoint中放映：第5页进入后自动播放一次正常速度，再播放明确标记的0.25x回放。回放仍是原70个源帧，仅改变展示速度；没有补充真实输入帧、插值或新预测。macOS PowerPoint已观察到正常帧序和慢放标识。其他软件/平台、完整旁白录制及最终视频时长尚未验证。

| 页 | 内容 | 主要证据 |
|---|---|---|
| 1 | 目标与检查点 | 既有NYU开发例图 |
| 2 | 三条并列实验分支 | 各部分README，4种方法 |
| 3 | StereoSGBM | Adirondack原图裁剪，15场景MAE及覆盖率 |
| 4 | UniDepthV2 / NYU | 冻结dev/test表，最近中位数的开发案例1426 |
| 5 | DAV2 / VDA同源视频 | 正式70帧对照、一名用户的限定主观反馈 |
| 6 | dev795区域诊断 | regions.csv的距离分组及GT跳变带统计 |
| 7 | 两个局限案例 | 0722最大边界差、0458最大整图AbsRel |
| 8 | 完成范围与未来计划 | 改进/消融/新测试/背景虚化均未实施 |

图表底层数据取既有CSV，因Excel数字精度限制仅在演示图表中四舍五入到小数点后6位，显示3位；完整原始数值保留在CSV，不修改科研结果。距离分组支持图像数不同；GT跳变带不是语义边界标签；20%是已有image-equal AbsRel贡献，不能推广为所有误差或因果解释。视频相对深度不能当米制精度或泛化排名。

## 源码与复建

- [build_ppt_draft.mjs](build_ppt_draft.mjs)：在Artifact Session中编辑8页、备注、原生图表/表格，导出逐页PNG/layout和模型proto。
- [prepare_ppt_media.py](prepare_ppt_media.py)：先核对正式视频SHA，再用FFmpeg生成带速度标识的演示回放与首帧；不运行模型。
- [export_ppt_proto.mjs](export_ppt_proto.mjs)：恢复JSON序列化后的图片字节数组，使用Artifact Tool导出PPTX。
- [embed_ppt_video.py](embed_ppt_video.py)：在第5页唯一海报上添加原生电影关系和入页启动时序，保留布局与其余对象。
- [finalize_ppt_draft.mjs](finalize_ppt_draft.mjs)：用Presentations技能检查结构、布局、Arial、表格/图表及重新导入；为新图表生成6位小数的Excel快照。候选、交付和验证收据使用不同路径；禁止覆盖。
- [assets/provenance.json](assets/provenance.json)：新增双目例图为原保全目录的逐字节副本，其余图直接复用results中的既有PNG。

在Codex中载入Presentations技能和捆绑依赖，再在Artifact Session调用：

```js
var fs = await import('node:fs/promises');
var builder = await import('file://' + repo + '/reports/midterm_video/build_ppt_draft.mjs');
await artifactSession.run(async ({presentation}) => {
  nodeRepl.write(await builder.buildDraft(presentation, {fs, repo, buildDir}));
}, {artifactType:'presentation'});
```

`repo`和`buildDir`用本机实际路径；`buildDir/media`先由下述媒体命令创建。不要直接JSON.load后导出而丢失Uint8Array图片数据。实际使用的构建目录是`outputs/midterm_ppt_20261116/build`。

```bash
python reports/midterm_video/prepare_ppt_media.py --repo . --ffmpeg "$FFMPEG" --output "$BUILD/media"
"$RUNTIME_NODE" reports/midterm_video/export_ppt_proto.mjs --proto "$BUILD/presentation.proto.json" --output "$BUILD/candidate_base.pptx" --runtime-node-modules "$RUNTIME_NODE_MODULES"
python reports/midterm_video/embed_ppt_video.py --input "$BUILD/candidate_base.pptx" --movie "$BUILD/media/depth_comparison_normal_then_quarter.mp4" --output "$BUILD/candidate_movie.pptx"
"$RUNTIME_NODE" reports/midterm_video/finalize_ppt_draft.mjs --workspace "$TASK_OUTPUT" --candidate "$BUILD/candidate_movie.pptx" --output "$DELIVERY/new_draft.pptx" --skill-dir "$PRESENTATIONS_SKILL" --python "$RUNTIME_PYTHON" --receipt "$BUILD/new_validation.json" --runtime-node-modules "$RUNTIME_NODE_MODULES"
```

这些变量由当前机器/技能捆绑路径设置，不进入共享文档；FFmpeg要求libx264/drawtext，当前媒体脚本使用macOS Arial字体文件。需要原正式并排视频；干净clone不包含该大媒体。验证收据、模型proto、完整逐页渲染及试制版本在忽略outputs，不提交Git。

## 已检查与待办

已逐页查看Artifact Session渲染，并在实际PowerPoint全屏查看8个版式；导出时修复图片字节恢复、内容类型命名空间、图表Excel精度与视频启动问题。最终v2结构/布局零问题，8页、9张非空PNG、2表、2图/2个内嵌工作簿、8页备注及电影SHA均核验；最终第5页正常与0.25x播放均已观察。

下一步：两位成员审阅措辞、确认封面署名与发言分段，依备注试讲计时，再录制并核验≤5分钟成片和Canvas回执。4:40是计划，不是已测录制时长。科研工作继续停在T04；不借制作展示启动T05/T06。
