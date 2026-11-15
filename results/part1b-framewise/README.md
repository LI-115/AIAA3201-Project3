# DAV2 验证证据

2026-11-12正式70帧已完成模型推理及双端产物审计：[summary](formal70_20261112/summary.json)、[服务器审计](formal70_20261112/audit_server.json)、[本地审计](formal70_20261112/audit_local.json)、[归档来源](formal70_20261112/archive_provenance.json)。[与VDA同源比较及AI静态检查](../video-comparison70/README.md)已完成，2026-11-15已记录[用户主观视频反馈](../video-comparison70/human_review_20261115.json)，报告整理待。

输出为 `[70,360,640]` 有限float32，24FPS，源索引0–69；manifest SHA与共享输入一致，完整NPZ已下载并核对SHA。高层API同步耗时5.108188s，约72.974ms/真实帧；峰值allocated433,659,904字节。仅一次预热后观测，FP32，网络输入 `[1,3,518,924]`，不作为独占/纯forward测速。启动门禁曾连续空闲，但加载阶段出现其他进程，前后利用率快照为0%；没有连续测量推理期间的并发活动，不能断言独占或无干扰。[匿名资源快照](formal70_20261112/gpu_snapshots_anonymized.json)保留数值，原始快照留忽略outputs。

归档summary仅将command中的资产绝对路径替换为逻辑占位符；审计中的summary SHA指原始未脱敏summary，其hash见归档来源，不指Git中的脱敏副本。完整输入、NPZ和视频不进Git。

[smoke_user_report.json](smoke_user_report.json)是用户提供服务器stdout的归档，1帧、0.0626s/frame、峰值allocated 0.40GiB。不是本次从GPU重跑所得，也未取回该运行预览。

上述旧单帧日志保留历史标签；模型及下一步见 [Part 1-B](../../docs/parts/part1b-framewise/README.md)。70帧素材核查见 [报告](../../reports/VIDEO_100_FRAME_CHECK.md)。不以旧单帧数值作为最终视频吞吐量或画质证明。
