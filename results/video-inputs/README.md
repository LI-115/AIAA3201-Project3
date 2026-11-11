# 正式视频共享输入准备

2026-11-11用户转述老师澄清：超过100帧取前100，不足100取全部。规则见 [来源记录](../../assets/video/course_protocol_20261111.json)，未独立查看教师原文；据此指定过山车的70个真实帧可作为正式输入。

**本目录只有输入准备与CPU预检证据，没有正式模型预测。** 早先1/23帧smoke仍保留原标签，不重新归类为正式结果。

- [70帧清单](rollercoaster70/frame_manifest.json)：源视频SHA、完整扫描70帧、选取全部70帧，24FPS，缩放后360×640；逐帧PNG文件hash及RGB字节hash。
- [准备/模型资产预检](rollercoaster70/preparation.json)：70张PNG已重新读回并核验；DAV2/VDA固定源码和权重严格校验均PASS，`inference_executed=false`。
- [准备状态](rollercoaster70/input_status.json)与[归档来源](rollercoaster70/archive_provenance.json)：按字节复制，完整PNG留忽略的 `outputs/course_shared_rollercoaster70_20261111/frames`。

清单SHA-256：`7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300`。该清单在Mac上完整解码一次生成；后续两个模型只读同一批PNG，不各自重新解码MP4。传输后必须再验证PNG文件及RGB字节hash，才能保证与这批输入一致。

新入口是 `shared_video_frames.py`、`course_video_infer.py` 和 `audit_course_video.py`。使用命令见 [统一运行说明](../../docs/parts/video-comparison.md)。2026-11-12已实际登录并完成服务器双环境预检，见[原始预检JSON](server_preflight_20261112/archive_provenance.json)；用户选择等待空闲；随后DAV2正式70帧已通过双端审计，见[结果](../part1b-framewise/README.md)，VDA也已完成，见[正式同源比较](../video-comparison70/README.md)。原冻结DAV2脚本和VDA smoke入口保持不动。
