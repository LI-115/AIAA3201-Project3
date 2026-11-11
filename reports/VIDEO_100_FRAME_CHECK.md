# Project 3：指定视频帧数核查及课程解释更新

**2026-11-11更新：用户转述已问老师，超过100帧取100，不足取全部。当前指定视频正式使用全部70帧，数量阻塞已解除。** [规则/来源记录](../assets/video/course_protocol_20261111.json)标明用户转述，未独立查看教师原文；[共享70帧入口](../docs/parts/video-comparison.md)已准备并CPU预检通过，正式GPU运行尚未执行。

以下为2026-11-04的历史核查。视频确实只有70帧的事实保留；其中“必须100帧/等待新素材”的旧执行解释已被上述老师澄清取代，旧smoke状态不变。


核查日期：2026-11-04。结论：课程指定的官方 `davis_rollercoaster.mp4` 本身只有 **70 帧**，与“前 100 帧”要求不匹配。用户已明确保留 100 帧目标，当前不再安排 70 帧试跑作为执行主线。

## 证据

| 核查项 | 结果 |
|---|---|
| OpenCV 文件头帧数 | 70 |
| OpenCV 逐帧读取到结束 | 70，无提前限制 |
| FFmpeg 独立完整解码 | 70，正常结束，退出码 0 |
| 视频属性 | 960×540、24 FPS、约 2.917 秒 |
| 文件完整性 | 本地文件 1,809,560 字节，Git blob SHA-1 与官方 main 完全一致 |
| 官方文件历史 | 当前路径 API 只返回 2025-01-21 的 `add demo` 记录，未发现后来截短此路径文件的记录 |
| DAVIS 原始官方清单 | `rollercoaster` 的 `num_frames: 70`，2017 test-dev |

本地文件 SHA-256：`7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8`。

Git blob SHA-1：`f385e1bb30f90b48e0c6a8f485b8ff4862f082a5`。因此并非传输缺少 30 帧，也不是读取程序只读了 70 帧。

## 官方来源

- [Video Depth Anything 指定示例](https://github.com/DepthAnything/Video-Depth-Anything/blob/main/assets/example_videos/davis_rollercoaster.mp4)
- [该文件的提交历史](https://github.com/DepthAnything/Video-Depth-Anything/commits/main/assets/example_videos/davis_rollercoaster.mp4)
- [DAVIS 官方 db_info.yaml](https://github.com/davisvideochallenge/davis-2017/blob/master/data/db_info.yaml)：搜索 `name: rollercoaster`，其下记录 `num_frames: 70`。
- [官方视频加载代码](https://github.com/DepthAnything/Video-Depth-Anything/blob/4f5ae23172ba60fd7bc11ef671cca678842c7072/utils/dc_utils.py)：`process_length`/`max_len` 只是上限，读到视频结束就停止；设置 100 不会增加源视频帧数。

## 如何满足 100 帧

保留原有单帧验证结果。正式实验需要课程方提供该场景至少 100 帧的新素材，或明确允许另一段不少于 100 帧的视频，随后两种模型使用同一片段的前 100 帧。不能把重复、插值或改帧率后凑出的数量当成原始 100 帧。

已检查同库还有 Tokyo-Walk_rgb.mp4，但本次下载未完成，未确认帧数，也未选作替代素材。此前试跑方案仅为调试准备，不再作为用户当前执行任务。

可向教师核对的文字（仅草稿，未发送）：

> 老师您好，Project 3 要求对 davis_rollercoaster.mp4 的前 100 帧进行比较，但课程链接中的官方文件经 OpenCV 和 FFmpeg 完整解码均为 70 帧，DAVIS 官方清单也标注 rollercoaster 为 70 帧。我们会按 100 帧要求完成，请问是否有另一份至少 100 帧的指定视频，或者允许使用其他片段的前 100 帧？

原实验目录的完整解码日志位于 `reports/video_source_audit/ffmpeg_decode.txt`（未随仓库分发）；摘要和来源记录已导出为 [video_source_evidence.json](video_source_evidence.json)。本次未修改正式视频，不将视频数量矛盾归因于模型或环境。
