# 2026-11-16 · 中期PPT初稿与播放检查

- 执行者 / GitHub账号：Codex在用户授权的LI-115工作区执行；不据此认定两名成员的实际分工。
- AI辅助工具与人工复核：Codex、Presentations技能/Artifact Session、FFmpeg、PowerPoint UI检查；本轮没有新增人工审阅，引用的是11月15日已有用户视频反馈。
- 任务ID / 分支 / commit：T07；`docs/midterm-ppt-draft`，基于内容方案`0367715`；本记录随本次提交，提交号用Git查询，不预测hash。
- 工作开始/结束与时区：2026-11-16，Asia/Shanghai；起始时分未单独记录，15:48后完成交接与CPU复核，结束以本次Git时间为准。

## 目标和改动

用户要求先按既有中期内容生成PPT。交付8页英文16:9初稿，沿用4:40分镜；内容包括三条并列实验分支、双目/NYU基线、同源视频、dev诊断、局限及未来计划。每页有英文旁白与来源备注，包含2张可编辑表、2张可编辑图/Excel快照及第5页内嵌视频。

新增`reports/midterm_video`中的构建、媒体准备、proto导出、视频嵌入及校验包装脚本；双目精简图为已保全旧产物的exact copy，新增来源SHA。更新根README/STATUS/AI_HANDOFF、报告README/索引、工作日志。既有实验脚本、原始预测和基线结果不改。

## 输入与关键命令

- 接手工作区干净，前一分支为内容方案；新建独立PPT分支。使用已存在结果PNG、regions.csv、英文旁白和SHA固定的正式并排视频；不读NYU全量GT/预测、不触发GPU。
- 本机macOS arm64，采用Presentations技能捆绑Artifact Tool/Node/Python，Arial；在Artifact Session回调内调用`buildDraft`，逐页输出PNG/layout与proto。模板选择器不可用，使用自定简洁学术版式；没有合成实验图。
- 实际执行`prepare_ppt_media.py --repo <repo> --ffmpeg <本机既有FFmpeg> --output outputs/midterm_ppt_20261116/build/media`，先核对源视频SHA。正常播放加明确标识的0.25x回放，无插值、无新增真实源帧或预测。完整媒体仍留outputs。
- 使用捆绑Node执行`export_ppt_proto.mjs`，最终基底`candidate_base_v4.pptx`；再执行`embed_ppt_video.py`，最终候选`candidate_with_video_v5.pptx`。最终通过本地`build/finalize.mjs`调用技能`finalizePresentation`；共享包装`finalize_ppt_draft.mjs`记录等价参数且语法检查通过。
- 校验约束：8页、16:9、Arial、native tables slides2/4、native charts slide6；为全新图表主动创建Excel快照。演示图表数值舍入6位以符合Excel精度，源CSV完整数值不变，显示3位。
- `envs/video/bin/python scripts/verify_repository.py`；`git diff --check`；捆绑Node对finalizer包装语法检查；`python3 -m py_compile`检查2个Python脚本。

机器绝对路径、捆绑运行时位置及本地临时参数留忽略outputs/LOCAL_CONTEXT，不向Git暴露个人路径或认证资料。

## 证据与核验

交付`outputs/midterm_ppt_20261116/deliverables/AIAA3201_Midterm_Draft_v2.pptx`，9,686,881字节，SHA `2fae52275c88319efa70687bf3e8cd6373c7e26fe37250c38b11a41279dfcdf1`。精简元数据见[清单](../reports/midterm_video/ppt_draft_20261116.json)，使用说明见[PPT索引](../reports/midterm_video/PPT_DRAFT.md)。

已逐页检查所有Artifact Session渲染，并在PowerPoint全屏检查8页版式。最终v2重新打开无修复提示；第5页进入即播放，已实际观察正常速度source013及0.25x标识/source038。该UI检查验证播放与展示，不产生新的科研稳定性评分，也不替代成员审阅。

最终技能收据`outputs/midterm_ppt_20261116/build/finalizer-validation-v2.json`：package integrity与layout均0 findings，2图标题/数据/工作簿门禁通过，2表通过，Arial编码检查与8页重新导入通过。额外读取交付ZIP，核对9张PNG均非空且有PNG签名、8页备注、2表、2图、2工作簿、入页启动时序及完整内嵌电影SHA一致。没有把预览正常就当作PPTX媒体正确。

构建中发现并修复：JSON序列化的Uint8Array图片需显式恢复；初次媒体patch需保持content-types默认命名空间；完整浮点literal不满足Excel数字精度，改为明示的6位演示舍入；点击启动在本机未成功，改为入页自动播放且重新验证；最终收据使用新路径，避免覆盖保护失败。试制版本保留在忽略outputs，交付以v2/SHA为准。

仓库一致性检查通过：284文件、418本地链接、冻结14脚本/46 JSON及双目/NYU精简表；不包括重新推理或科研指标重算。协议夹具由GitHub CI另行验证。本轮未更改实验数值。CI状态以本分支最新提交的GitHub检查为准。

## 结论、限制与下一步

T07的首版PPT已完成，可供两人审阅。尚未补封面署名、确认发言分段、录音、成片、实测总时长或Canvas提交；4:40仍是计划。其他播放器/平台的兼容性未验证。PPT内含完整视频，按大媒体约定留忽略outputs，经本轮对话交付；GitHub同步可复建源码、精简素材、来源清单与交接。分支用草稿PR，未合并、未公开仓库。

下一位成员/AI先打开上述v2，以备注试讲计时，确认署名和分段后录制≤5分钟成片并检查回执。若修改布局，用新输出路径重建及逐页复核；不覆盖冻结原始结果。T04科研停点保持，实际改进/搜索/消融/新test654评价及背景虚化继续留待中期之后。
