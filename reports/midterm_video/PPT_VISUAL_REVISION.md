# 中期PPT多图修订版

当前推荐：[评论小修v6](PPT_REVIEW_FIXES.md)与[新讲稿](NARRATION_REVIEW_EN.md)。下文为较早版本记录。

最新推荐使用[2026-11-17逻辑修订v5](PPT_NARRATIVE.md)，下文保留v4历史记录。

2026-11-16按用户反馈，将首版8页扩为10页，仍计划4分40秒。封面按用户提供顺序加入KamSeng LEI（50024680）和Zixiang Zeng（50026535），不据此分配A/B任务或贡献。

## 当前交付

`outputs/midterm_ppt_visual_20261116/deliverables/AIAA3201_Midterm_Illustrated_v4.pptx`，14,022,165字节，SHA见[导出清单](ppt_visual_revision_20261116.json)。该文件含完整内嵌电影，留忽略outputs并通过对话交付；Git记录源码、精简素材和审计。上一版PPT及原生成脚本全部保留。

- 第2页在原生方法表下增加三分支的6张输入/输出预览。
- 新第4页展示MotorcycleE的完整六联图，含标定深度、无效区和绝对视差误差。
- 新第6页展示NYU1178及0452的RGB/filled GT/预测/误差，对应原诊断已选案例，未新增方法筛选。
- 图片对象由9增为18（六联图等每个对象内仍有多个面板）；保持2张可编辑表和2张可编辑诊断图/Excel快照。
- 第7页保留自动启动的正常速度及明确标记的0.25x回放。仍只有原70个真实源帧，无新预测/插值。
- 每页备注已换为[10段英文讲稿](NARRATION_VISUAL_EN.md)，规划总时长280秒；尚未录制或测得成片时长。

## 页面与计划时间

| 页 | 内容 | 时段 |
|---|---|---|
| 1 | 目标、署名 | 00:00–00:20 |
| 2 | 三分支方法及预览 | 00:20–00:50 |
| 3 | 双目汇总及Adirondack | 00:50–01:10 |
| 4 | MotorcycleE六联图 | 01:10–01:30 |
| 5 | NYU表格及中位案例 | 01:30–02:00 |
| 6 | NYU开发案例图组 | 02:00–02:25 |
| 7 | 同源视频 | 02:25–03:15 |
| 8 | 开发集区域诊断 | 03:15–03:55 |
| 9 | 局限案例 | 03:55–04:20 |
| 10 | 未来计划 | 04:20–04:40 |

## 源码与复建

在原[PPT复建步骤](PPT_DRAFT.md)中改用以下新入口和独立输出目录：

- [build_ppt_visual_revision.mjs](build_ppt_visual_revision.mjs)：Artifact Session回调调用`buildVisualRevision`，10页布局/备注，原图以文件资源引用渲染；最终导出将其嵌入。
- [export_ppt_proto.mjs](export_ppt_proto.mjs)：沿用原导出器。
- [embed_ppt_visual_video.py](embed_ppt_visual_video.py)：仅在第7页唯一海报上嵌入电影及入页播放时序。
- [finalize_ppt_visual_revision.mjs](finalize_ppt_visual_revision.mjs)：10页契约，native tables2/5、charts8，Arial、可编辑Excel快照及导入检查。
- [assets/provenance.json](assets/provenance.json)：新增MotorcycleE/Shelves均为保全旧结果的原样副本。科学图像没有重新生成或改变数值映射。

## 核验与剩余工作

10张PNG已逐页查看；v3实际PowerPoint打开无修复提示，并检查变动的第1/2/4/6页；第7页正常source002和0.25x/source024已实际观察。最终v4仅修正第2页预览的原始比例，已重新渲染/查看并完整通过包门禁；没有再对v4做一遍原生播放器检查，电影字节/启动时序保持核对。包结构/布局门禁均零问题，重新导入成功；额外核对18张非空PNG、10页备注、两表/两图/两工作簿、电影SHA与入页时序，未发现外链图片/视频或本机路径写入PPTX。

初次Session事务因重复嵌入字节超出字符串上限回滚；改为文档支持的本地文件资源引用后提交成功，最终PPTX已核实完全嵌入且无外链。没有因为编辑器错误而把未保存模型标为完成。完整布局/验证收据和中间文件留忽略outputs。

下一步两人按新讲稿试讲计时、确定发言分段、录制≤5分钟视频并核验Canvas提交。数据用途详见[共享包核查](DATASET_SCOPE_REVIEW.md)；当前不新增训练或改进实验。
