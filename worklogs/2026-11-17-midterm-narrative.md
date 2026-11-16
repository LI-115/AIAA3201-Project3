# 2026-11-17 · 中期PPT逻辑与结尾修订

- 执行者 / GitHub账号：Codex辅助，授权GitHub身份LI-115；不推断两位成员的实际贡献。
- AI辅助工具与人工复核：Presentations技能、Artifact Session、捆绑Artifact Tool、Python ZIP/XML审计、macOS PowerPoint原生检查；本轮新版本尚未经两位成员试讲复核。
- 任务ID / 分支 / commit：T07；`docs/midterm-narrative`；源`6c44da40b5e37a83515fbbc67fbeb43b2c0dc763`，本记录与改动同次提交，准确commit见Git历史。
- 工作开始/结束与时区：2026-11-17，Asia/Shanghai（会话日期）；精确起止未记录，未用主机时钟倒推实验日期。

## 目标和改动

用户认为原PPT逻辑不够清楚，希望结尾突出当前limit与未来优化。新增`reports/midterm_video/build_ppt_narrative.mjs`、专用电影/最终导出入口和`NARRATION_STORY_EN.md`。复用旧图与基线，按目标—评价问题—证据—诊断—局限—验证重排。NYU连续展示，第8页电影，第9/10页分别局限/未来，最后75秒；删去独立MotorcycleE画廊页但保留原资产/旧版本。姓名学号沿用户顺序。

更新根README/STATUS、报告提交README、交接、内容与旧版本索引、新`PPT_NARRATIVE.md`及导出JSON。未改任何冻结脚本、预测或科研结果。未启动改进、选参、消融、新test评价、应用或GPU运行。

## 输入与关键命令

已有15场景、NYU冻结汇总、dev795诊断与6例、同源70帧比较和用户主观反馈；源commit见上。复用v4的三项`build/media`资产，电影SHA `baad0ce5db552b4b3bfade70bed46554c61e18a30c706cda103f0ec472c3bd80`。没有读取新完整预测/数据或登录服务器。工作区开场干净；保留原分支与所有旧版本。旧PowerPoint窗口可能有未保存编辑，未保存/关闭它，新文件单独打开。

在Artifact Session回调调用`buildNarrative`，输出proto、10PNG/layout；实际执行：

```bash
"$RUNTIME_NODE" reports/midterm_video/export_ppt_proto.mjs --proto "$BUILD/presentation.proto.json" --output "$BUILD/base.pptx" --runtime-node-modules "$RUNTIME_NODE_MODULES"
python reports/midterm_video/embed_ppt_narrative_video.py --input "$BUILD/base.pptx" --movie "$BUILD/media/depth_comparison_normal_then_quarter.mp4" --output "$BUILD/movie.pptx"
"$RUNTIME_NODE" reports/midterm_video/finalize_ppt_narrative.mjs --workspace "$TASK_OUTPUT" --candidate "$BUILD/movie.pptx" --output "$DELIVERY/AIAA3201_Midterm_Story_v5.pptx" --skill-dir "$PRESENTATIONS_SKILL" --python "$RUNTIME_PYTHON" --receipt "$BUILD/validation_v5.json" --runtime-node-modules "$RUNTIME_NODE_MODULES"
"$RUNTIME_NODE" --check reports/midterm_video/build_ppt_narrative.mjs
"$RUNTIME_NODE" --check reports/midterm_video/finalize_ppt_narrative.mjs
envs/video/bin/python -m py_compile reports/midterm_video/embed_ppt_narrative_video.py
envs/video/bin/python scripts/verify_repository.py
git diff --check
```

变量解析与复建见`PPT_NARRATIVE.md`；机器路径/运行依赖不写入共享文档。独立ZIP/XML脚本读取最终包，检查数量、图像签名、电影SHA、无外链媒体/本机路径及署名，保存清单。

## 证据与核验

- 交付：`outputs/midterm_ppt_narrative_20261117/deliverables/AIAA3201_Midterm_Story_v5.pptx`，13,375,603字节，SHA `a6295771d55ff312b05091b303c9214dcb8b23662e1acc33e54ccedbb621e37e`。媒体PPT/完整预览留忽略outputs，经对话交付。
- `build/validation_v5.json`：包/布局零问题，Arial策略通过、10页重新导入通过；native tables2/4/9/10，charts6与两份Excel快照通过。门禁不等于人工原生检查。
- 10张Artifact Session PNG已逐页查看；最终v5实际PowerPoint打开无修复提示，原生全屏检查9/10页可读；第8页观察正常source019及0.25x/source036。未重复原生检查全部10页，其他播放器未验。
- 独立ZIP审计通过：10页、17图片对象（所有PNG非空/签名正常）、4表、2图/2xlsx、10备注、准确姓名学号、电影字节相同、入页delay0、无外链媒体/本机路径。摘要为`reports/midterm_video/ppt_narrative_20261117.json`。
- 新JS两入口语法及Python编译通过。仓库CPU检查初次因本日志尚未创建而报链接缺失；补齐后重跑通过：309文件、499本地链接、14冻结脚本、46证据哈希，精简Stereo/NYU表一致；`git diff --check`通过。保全检查只验证既定14脚本/46JSON等契约，不代表重新运行实验。

## 结论、限制与下一步

叙事修订与结尾验收完成。10页计划280秒，讲稿约589词；实际录制时长、录音、成片、Canvas提交未完成。优化候选未实现/未测收益；边界带只贡献约20%已有AbsRel，须检查全局/非边界伤害。BMX/tennis无米制深度标签，只能作为以后定性扩展。原基线、方案和T04停点不变。

下一位成员/AI先读`reports/midterm_video/PPT_NARRATIVE.md`，打开v5，按`NARRATION_STORY_EN.md`分配发言并完整试讲计时，再制作≤5分钟视频及核对Canvas回执。不得按未来计划自动恢复T05/T06。源码/讲稿/交接推送私有分支并建叠加draft PR，不合并；PR链接以本轮最终回复和GitHub为准。
