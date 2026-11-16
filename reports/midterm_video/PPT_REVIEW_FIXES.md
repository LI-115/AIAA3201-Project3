# 中期PPT评论小修 · 2026-11-17

当前推荐：`outputs/midterm_ppt_comments_20261117/deliverables/AIAA3201_Midterm_Reviewed_v6.pptx`，13,162,485字节；[SHA、来源和核验清单](ppt_review_fixes_20261117.json)。保留v5的10页顺序、署名、真实科学图像和内嵌同源电影。文件含完整媒体，留忽略outputs并由对话交付；Git同步源码、讲稿、摘要和交接，旧版本不覆盖。

## 对评论的落实

| 评论 | 本次处理 |
|---|---|
| 第2页说明原理 | 方法表加入How it works：左右匹配/视差与标定、单RGB预测距离、DAV2逐帧/VDA联合多帧；数据数量留在结果页 |
| 双目输入应有左右图 | 两个缩略图改成Shelves真实im0/im1，原字节嵌入、保持比例；数据图片仅留忽略媒体目录和PPT，Git记录SHA |
| 改进对象及输入明确 | 第10页写明已有UniDepthV2深度预测，输入为对应RGB和冻结深度，候选为RGB引导局部深度后处理 |
| 改进验证具体 | 保留原预测/普通平滑/引导细化及去引导消融，明确边界、非边界、全图误差和额外耗时，冻结后才full test654 |
| 诊断一句话 | 第6页主句为“Boundary regions have higher local error, but most error lies elsewhere.”；15%/20%和GT跳变代理作为辅助信息 |
| 压缩重复案例 | 保持v5已删除的独立双目画廊；第5/7页只快速讲12/13秒，为方法页增加15秒，总页数/时长保持 |
| 指标、黄色框和操作提示 | 第4页加AbsRel ↓、RMSE (m) ↓、δ1 ↑，讲稿解释；第4/5/7页标黄框为evaluation crop；视频自动播放提示移入备注 |

## 分镜与讲稿

[新版英文讲稿](NARRATION_REVIEW_EN.md)已进入10页备注，正则计数573词（连字符词合并），计划280秒；实际时长仍需试讲。最后75秒的局限/未来两页保持。所有改进/消融/应用仍为未验证计划，当前不训练或恢复T05/T06。

| 页 | 内容 | 时段 |
|---|---|---|
| 1 | 目标/署名 | 00:00–00:15 |
| 2 | 方法原理 | 00:15–00:55 |
| 3 | 双目结果 | 00:55–01:20 |
| 4 | NYU结果/指标解释 | 01:20–01:50 |
| 5 | 快速案例对比 | 01:50–02:02 |
| 6 | 诊断发现 | 02:02–02:27 |
| 7 | 快速困难案例 | 02:27–02:40 |
| 8 | 同源视频 | 02:40–03:25 |
| 9 | 当前局限 | 03:25–04:00 |
| 10 | 未来验证 | 04:00–04:40 |

## 复建和验证

沿用[v5复建流程](PPT_NARRATIVE.md)，Artifact Session调用`build_ppt_review_fixes.mjs`的`buildReviewFixes(presentation,{fs,repo,buildDir})`。新`buildDir`为`outputs/midterm_ppt_comments_20261117/build`。媒体目录复用v5的电影/海报/来源，并从已核验课程数据拷贝`MiddEval3/trainingQ/Shelves/im0.png`为`stereo_left.png`、im1为`stereo_right.png`。SHA见清单；原数据/环境不搬动，不提交Git。没有用生成图替代输入。

```bash
"$RUNTIME_NODE" reports/midterm_video/export_ppt_proto.mjs --proto "$BUILD/presentation.proto.json" --output "$BUILD/base.pptx" --runtime-node-modules "$RUNTIME_NODE_MODULES"
python reports/midterm_video/embed_ppt_narrative_video.py --input "$BUILD/base.pptx" --movie "$BUILD/media/depth_comparison_normal_then_quarter.mp4" --output "$BUILD/movie.pptx"
"$RUNTIME_NODE" reports/midterm_video/finalize_ppt_narrative.mjs --workspace "$TASK_OUTPUT" --candidate "$BUILD/movie.pptx" --output "$DELIVERY/AIAA3201_Midterm_Reviewed_v6.pptx" --skill-dir "$PRESENTATIONS_SKILL" --python "$RUNTIME_PYTHON" --receipt "$BUILD/validation_v6.json" --runtime-node-modules "$RUNTIME_NODE_MODULES"
python reports/midterm_video/audit_ppt_review.py --input "$DELIVERY/AIAA3201_Midterm_Reviewed_v6.pptx" --source "$V5_SOURCE" --receipt "$BUILD/validation_v6.json" --media-dir "$BUILD/media" --output "$BUILD/content_audit_v6.json"
```

变量取当前捆绑路径和独立输出目录，候选/最终路径不能覆盖旧文件。包/布局零问题，重新导入通过；10张PNG逐页查看，最终PowerPoint原生检查2/4/6/7/8/10页，第8页顺序进入实际观察正常source009及0.25x/source069。未重复原生检查所有10页，其他平台/播放器未验。

独立[audit_ppt_review.py](audit_ppt_review.py)检查评论要求、17图像对象、4原生表/2图/2xlsx、10备注、左右输入嵌入SHA、电影SHA/入页delay0、无外链媒体/本机路径；v5指标表数据行和图表数值缓存完全相同。该审计验证内容/结构，不评价科研方法或重新运行基线。

## 录制接续

重新开始放映并顺序进入第8页，自动正常/慢放已验证。检查中快速跳过第8页、再倒回时未自动重播；需要重播时先结束并重新放映。完整录屏后再检查电影和总时长；当前尚无录音、成片或Canvas提交回执。两人下一步按新备注试讲，案例页只快速点出差异，重点解释方法和最后两页。科研继续停在T04诊断。
