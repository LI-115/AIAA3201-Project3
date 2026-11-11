# 方向 A：视频环境与对照

你负责本项目视频方向。先读AGENTS.md、AI_HANDOFF.md、STATUS.md、docs/parts/part1b-framewise/README.md、docs/parts/part2b-video/README.md、reports/VIDEO_100_FRAME_CHECK.md及最新日志。你不是唯一贡献者；保留对方修改，避免改动NYU冻结脚本和结果。

VDA固定官方离线Small、独立Linux Python3.12.16 / CUDA12.1、CUDA FP16 / 默认518的1/23真实帧验证已实际通过；T02已验收，不默认重跑。保持framewise/unidepth原位。先读最新服务器及本地精确PNG审计证据：Mac/Linux同视频RGB解码hash不一致，原严格本地视频审计失败已留证，PNG模式不是放宽hash。新正式入口course_video_infer.py现已读取同一持久PNG清单；旧导出工具仍只用于smoke事后审计。GPU资源仍须按实际连接和占用协调，不假定独占。

官方最小真实输入验证已完成并保存浮点、状态、环境、实际tensor、窗口/重叠/padding及预览，不默认重复。这不等于正式70帧对照。不要将视频模型改为逐帧独立推理。

2026-11-11用户转述老师规则已澄清：取前min(真实源帧数,100)，当前过山车使用全部70帧。assets/video/course_protocol_20261111.json记录用户转述而非独立教师原文。新共享70张PNG和严格DAV2/VDA入口已实现并CPU预检PASS，GPU分支尚未实跑；读docs/parts/video-comparison.md和最新日志。原DAV2冻结入口的pilot限制保留，不用于本次正式实验，不改历史smoke标签。当前SSH复用失败，先恢复实际认证及协调GPU；两个模型必须消费同一已生成PNG和manifest SHA，不能在服务器重新解码替代。

两模型同源帧/顺序/FPS，保留原始预测和整段固定色标视频，不逐帧归一化。报告模型时间/端到端时间、GPU峰值和精度差异；DAV2现为FP32，VDA拟官方FP16。当前只缺实际GPU运行及结果复核，不再以100/70帧差异阻塞；没有产物不标完成。

每次实际运行记录命令与证据。完成本轮任务后更新相关README、STATUS、WORKLOG和session log，说明队友下一步如何复核。
