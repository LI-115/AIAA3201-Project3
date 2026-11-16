# 2026-11-16 · 署名、多图PPT与共享下载包用途

- 执行者 / GitHub账号：Codex在LI-115授权工作区执行；姓名/学号由用户提供，未推断A/B分工。
- AI辅助工具与人工复核：Presentations技能、Artifact Session、PDF读取/渲染、PowerPoint UI检查；本轮无人类新增实验视觉评价。
- 任务ID / 分支 / commit：T07展示修订及只读数据范围核查；`docs/midterm-visual-revision`，基于队友导读`ea022f0`；本次提交号以Git为准。
- 工作开始/结束与时区：2026-11-16，Asia/Shanghai；具体起始分秒未单记，完成时间见Git。接手工作区干净，保留队友导读和旧PPT。

## 目标和改动

用户要求补KamSeng LEI/50024680和Zixiang Zeng/50026535、增加图片，并判断教师额外数据是否用于Part3/能否进行训练集比较。新建10页多图版与10段英文讲稿，保留原8页构建器和交付。新增6张三分支缩略图、MotorcycleE六联图和两张NYU开发图组；图片对象由9增18。原2表/2诊断图保持可编辑，电影移第7页，正常/0.25x播放不改变70真实输入帧。

用户随后明确数据指共享服务器公告对应的Downloads/project3_depth。核对本地核心文件SHA、Middlebury分区、BMX/tennis的RGB/二值mask；新增可复核JSON、只读CLI及数据用途分析。同步README、STATUS、AI_HANDOFF、数据/Part3/报告入口及工作日志。不登录GPU、不改实验或重跑模型。

## 输入与关键命令

素材来自既有PNG/CSV/汇总及SHA固定的正式并排视频。新增MotorcycleE/Shelves图为旧保全结果的exact byte copies，[来源](../reports/midterm_video/assets/provenance.json)；新增NYU图是原诊断已固定选择的1178/0452，不访问test来挑图。10页计划总计280秒，讲稿566词，实际成片时长未验证。

PPT在Artifact Session中调用`buildVisualRevision`，输出逐页PNG/layout/proto；用既有`export_ppt_proto.mjs`导出，`embed_ppt_visual_video.py`将原电影嵌入第7页，再调用`finalize_ppt_visual_revision.mjs`检查10页、Arial、native tables2/5、charts8、literal6位小数Excel快照和重新导入。完整实际参数/收据留忽略outputs。

共享包复核的实际命令（本机路径参数用变量代称）：

```bash
envs/video/bin/python reports/midterm_video/audit_shared_download.py \
  --input "$SHARED_DOWNLOAD" --prior-audit "$LEGACY_DATA_AUDIT" \
  --course-pdf "$COURSE_PDF" \
  --output outputs/midterm_ppt_visual_20261116/build/repeated_dataset_audit.json
```

该命令与首次本轮审计JSON逐字段完全一致。读取核心6文件SHA、全部150帧RGB SHA及所有mask像素值，不再次扫描1449张GT/预测。PDF用pypdf读取5页文字，并用pdftoppm查看完整第2/4页。官方NYU/Middlebury网页只读核对，链接在[分析](../reports/midterm_video/DATASET_SCOPE_REVIEW.md)。

## 证据与核验

最终交付`outputs/midterm_ppt_visual_20261116/deliverables/AIAA3201_Midterm_Illustrated_v4.pptx`，14,022,165字节，SHA `2e1759ab7df8c66e364ac80081a8109622756eb6f68fb40086cd6a3b5863e493`。[清单](../reports/midterm_video/ppt_visual_revision_20261116.json)与[使用入口](../reports/midterm_video/PPT_VISUAL_REVISION.md)。

- 10张PNG逐页检查，新增布局无溢出。PowerPoint打开v3无修复提示，检查第1/2/4/6页；第7页实际观察正常source002及0.25x/source024。
- 最终v4只修复第2页预览的比例，重新渲染/查看并通过全部包门禁，没有再对v4重做原生UI播放；内嵌电影SHA及启动时序保持核对。
- 最终结构/布局门禁零问题、Artifact Tool重导入10页成功；额外检查18张非空PNG、2表/2图/2工作簿、10备注、姓名/学号、无外链媒体及无本机路径嵌入PPTX。
- 初次Session事务因重复嵌入字节触及字符串上限而回滚，后采用支持的本地文件资源引用，事务成功；最终PPTX全部图片实际嵌入，非路径依赖。保留试制版本和收据于outputs。
- 数据审计见[JSON](../reports/midterm_video/shared_download_audit_20261116.json)：trainingQ15带GT、testQ15无GT；BMX80/tennis70 RGB和同名0/255 mask，RGB哈希均与11月5日旧审计一致。未发现这两个序列目录中的米制深度文件。
- NYU redownload的SHA匹配已验证好副本，旧根文件不匹配；本轮不再声称重做完整解码。已有基线使用好副本，历史结果无影响。
- 当前本地课程PDF第2/4页不要求额外数据，Part3要求一个轻量改进；教师公告仅用户转述，本轮未访问服务器/Canvas。PDF封面学期与当前日期的既有差异记录，不据此捏造新版课程要求。

本地仓库检查PASS：302文件、486本地链接、14冻结脚本/46历史JSON及双目/NYU精简表一致；2个Python/2个JS入口语法通过，git diff --check通过。GitHub CI以本分支最新检查为准。本轮科研核验限于归档一致性、文件SHA/目录/mask值；没有新GT指标重算、推理、训练、搜索、消融或测试评价。

## 结论、限制与下一步

PPT署名及多图修订完成。视频/讲稿仍需两人试讲、分段、录制和Canvas提交；旧8页与队友中文导读保持。PPT含完整视频留忽略outputs，经对话交付；Git同步源码/小图/来源/交接，不合并或公开仓库。

共享包不是Part3专用第二深度训练集。额外RGB/mask可供以后可选视频/应用定性案例，不能直接与NYU做监督深度训练集对照。若以后研究训练数据，先设计dev795内场景隔离的训练/验证、同一组件/初始化/训练预算，明确数据量/组成实验；不把test654纳入训练或选参，不将伪标签称为GT。本轮只给可行性判断，原边界候选仍未实施，T04停点保持。

下一位先打开最终v4并按10段讲稿试讲计时；如进入后续科研，先明确唯一机制及资源安排，不因共享目录公告自动启动训练。
