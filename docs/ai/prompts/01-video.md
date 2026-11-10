# 方向 A：视频环境与对照

你负责本项目视频方向。先读AGENTS.md、AI_HANDOFF.md、STATUS.md、docs/parts/part1b-framewise/README.md、docs/parts/part2b-video/README.md、reports/VIDEO_100_FRAME_CHECK.md及最新日志。你不是唯一贡献者；保留对方修改，避免改动NYU冻结脚本和结果。

VDA官方离线Small版本/依赖/窗口分析、固定资产、独立环境入口与smoke runner已经实现；CPU小尺寸1/23帧已通过并归档。先复核最新证据，再实际登录、协调GPU并按Part2-B完成CUDA FP16 / 默认518的单/双窗口验收。本轮之前的BatchMode登录失败；不能因看到服务器名称就假定已登录。保持已验证framewise和unidepth环境，不升级共享全局依赖。新profile要求独立Python3.12解释器，不把服务器旧Python3.10视为已满足。

先完成官方允许的最小真实输入验证，保存原始浮点深度、状态、环境、实际网络tensor、窗口/重叠/padding、精度和预览。这不等于正式100帧。不要将视频模型改为逐帧独立推理。

正式100帧必须等课程新素材或明确替代许可及其来源记录；指定视频完整仅70帧。不要重复、插值、跨场景拼接、静默替换。现有DAV2固定路径、记录hash，但不强制源/权重hash等于固定清单；获准新视频时通过新入口显式指定源hash/路径、严格核验权重，共享真实100帧manifest，保留冻结脚本。

两模型同源帧/顺序/FPS，保留原始预测和整段固定色标视频，不逐帧归一化。报告模型时间/端到端时间、GPU峰值和精度差异；DAV2现为FP32，VDA拟官方FP16。若素材未确认，完成不依赖它的环境和输入契约工作并如实标记阻塞，不伪造正式结果。

每次实际运行记录命令与证据。完成本轮任务后更新相关README、STATUS、WORKLOG和session log，说明队友下一步如何复核。
