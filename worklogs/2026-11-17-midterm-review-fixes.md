# 2026-11-17 · 中期PPT评论小修

- 执行者 / GitHub账号：Codex辅助，授权身份LI-115；不推断两位成员的贡献或A/B归属。
- AI辅助工具与人工复核：Presentations技能、Artifact Session、捆绑Artifact Tool、Python ZIP/XML内容审计、macOS PowerPoint；用户提供v4人工审阅意见，新v6尚待两人试讲复核。
- 任务ID / 分支 / commit：T07；`docs/midterm-comments`；源`debcbf93b1dd451e49af78bed7359ba60214de50`；本记录随小修同次提交，准确commit见Git历史。
- 工作开始/结束与时区：会话日期2026-11-17，Asia/Shanghai；精确起止未记录。

## 目标和改动

用户要求根据v4评论对v5小修，保留10页主线。新增`build_ppt_review_fixes.mjs`和`NARRATION_REVIEW_EN.md`：方法表解释匹配/单图/多帧，缩略图为真实左右图；第10页明确UniDepthV2已有深度、对应RGB/冻结深度输入、后处理候选和边界/非边界/整图/耗时检查；第6页突出直白发现，补指标方向/解释、黄框说明，自动播放操作提示移备注。方法页25秒增至40秒，案例页20/20减为12/13秒，总280秒，末75秒不变。

新增只读`audit_ppt_review.py`、导出清单和`PPT_REVIEW_FIXES.md`。更新README、STATUS、报告提交README、交接、旧版本/内容索引及工作日志。未改原builder、已验收脚本、预测、数据和科研结果；所有改进均为未来计划。开场工作区干净，新分支保留原分支；未操作其他用户改动。

## 输入与关键命令

v5作者模型和既有科研PNG/表/图/电影。新增展示输入为课程Middlebury trainingQ/Shelves的im0/im1（738×497、504818/504464字节），原字节复制到忽略build/media，native等比缩放；SHA见清单。没有向Git添加课程数据图片，没有新推理/训练或GPU访问。

Artifact Session回调调用`buildReviewFixes`，导出10页PNG/layout和proto；沿用已有导出/第8页电影/最终契约入口，实际执行的主要命令：

```bash
"$RUNTIME_NODE" reports/midterm_video/export_ppt_proto.mjs --proto "$BUILD/presentation.proto.json" --output "$BUILD/base.pptx" --runtime-node-modules "$RUNTIME_NODE_MODULES"
python reports/midterm_video/embed_ppt_narrative_video.py --input "$BUILD/base.pptx" --movie "$BUILD/media/depth_comparison_normal_then_quarter.mp4" --output "$BUILD/movie.pptx"
"$RUNTIME_NODE" reports/midterm_video/finalize_ppt_narrative.mjs --workspace "$TASK_OUTPUT" --candidate "$BUILD/movie.pptx" --output "$DELIVERY/AIAA3201_Midterm_Reviewed_v6.pptx" --skill-dir "$PRESENTATIONS_SKILL" --python "$RUNTIME_PYTHON" --receipt "$BUILD/validation_v6.json" --runtime-node-modules "$RUNTIME_NODE_MODULES"
envs/video/bin/python reports/midterm_video/audit_ppt_review.py --input outputs/midterm_ppt_comments_20261117/deliverables/AIAA3201_Midterm_Reviewed_v6.pptx --source outputs/midterm_ppt_narrative_20261117/deliverables/AIAA3201_Midterm_Story_v5.pptx --receipt outputs/midterm_ppt_comments_20261117/build/validation_v6.json --media-dir outputs/midterm_ppt_comments_20261117/build/media --output outputs/midterm_ppt_comments_20261117/build/content_audit_v6.json
```

变量按实际捆绑依赖设置，详细复建入口见`PPT_REVIEW_FIXES.md`，本机路径不写共享文档。首个Session编辑因不能通过style getter赋值回滚，改为完整style setter后成功；未把失败事务标为完成。独立ZIP审计初次遇绝对包内Target的前导斜杠，规范化后读取通过，没有修改PPT来掩盖审计问题。

## 证据与核验

- 独立交付`outputs/midterm_ppt_comments_20261117/deliverables/AIAA3201_Midterm_Reviewed_v6.pptx`，13,162,485字节，SHA `fa293a9a46a1185765bd9696c1df0896fc7f7bffdda37112d7afee83728fed4b`。旧v5保持原SHA；媒体PPT/完整渲染留忽略outputs，通过对话交付。
- `build/validation_v6.json`：结构/布局零问题，Arial、原生表图/Excel快照、10页重新导入通过；这些门禁不等于原生播放检查。
- 全10页PNG逐页查看，2/10页最后措辞微调后再次查看。最终v6 PowerPoint打开无修复提示，原生重点检查2/4/6/7/8/10页；新的放映中7→8顺序入页，实际观察正常source009和0.25x/source069。快速经过8页后倒回未自动重播，结束后重新放映恢复；录制接续须说明。
- 独立审计PASS：评论关键文本、17图像对象、4表（2/4/9/10）、2图/2xlsx（6）、10备注、左右输入嵌入SHA、同源电影SHA/入页delay0、无外链媒体/本机路径；v5指标数据行和chart数值缓存完全相同。汇总为`ppt_review_fixes_20261117.json`，未重算基线或读取完整预测。
- `node --check reports/midterm_video/build_ppt_review_fixes.mjs`及Python审计脚本编译通过；`envs/video/bin/python scripts/verify_repository.py`通过315文件/520链接/14冻结脚本/46证据哈希，精简Stereo/NYU表一致；`git diff --check`通过。检查不读取完整数据/预测或运行GPU。

## 结论、限制与下一步

小修交付完成；573词/计划4:40，未测实际录制时长。没有录音/成片/Canvas回执。原生检查覆盖重点页，不代表全部10页原生复查或其他播放器验证。第8页回退重播需要重启放映，录屏后检查电影和总时长。

下一位成员/AI打开v6，使用`NARRATION_REVIEW_EN.md`分段试讲，方法页讲清原理、两页案例快速带过，末75秒说明局限/未来。拟议改进为UniDepthV2输出后处理，无已测增益；只dev795选参，冻结后才完整test654。T04科研停点保持，不因演示自动恢复T05/T06。源码/日志推送独立私有分支并建叠加draft PR，不合并；PR链接以最终回复/GitHub为准。
