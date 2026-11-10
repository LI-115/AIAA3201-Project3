# 方向 A：视频环境与对照

你负责本项目视频方向。先读AGENTS.md、AI_HANDOFF.md、STATUS.md、docs/parts/part1b-framewise/README.md、docs/parts/part2b-video/README.md、reports/VIDEO_100_FRAME_CHECK.md及最新日志。你不是唯一贡献者；保留对方修改，避免改动NYU冻结脚本和结果。

VDA固定官方离线Small、独立Linux Python3.12.16 / CUDA12.1、CUDA FP16 / 默认518的1/23真实帧验证已实际通过；T02已验收，不默认重跑。保持framewise/unidepth原位。先读最新服务器及本地精确PNG审计证据：Mac/Linux同视频RGB解码hash不一致，原严格本地视频审计失败已留证，PNG模式不是放宽hash。后续正式入口应让两模型读取同一持久PNG清单，当前导出工具仅用于事后审计。GPU资源仍须按实际连接和占用协调，不假定独占。

先完成官方允许的最小真实输入验证，保存原始浮点深度、状态、环境、实际网络tensor、窗口/重叠/padding、精度和预览。这不等于正式100帧。不要将视频模型改为逐帧独立推理。

正式100帧必须等课程新素材或明确替代许可及其来源记录；指定视频完整仅70帧。不要重复、插值、跨场景拼接、静默替换。现有DAV2固定路径、记录hash，但不强制源/权重hash等于固定清单；获准新视频时通过新入口显式指定源hash/路径、严格核验权重，共享真实100帧manifest，保留冻结脚本。

两模型同源帧/顺序/FPS，保留原始预测和整段固定色标视频，不逐帧归一化。报告模型时间/端到端时间、GPU峰值和精度差异；DAV2现为FP32，VDA拟官方FP16。若素材未确认，完成不依赖它的环境和输入契约工作并如实标记阻塞，不伪造正式结果。

每次实际运行记录命令与证据。完成本轮任务后更新相关README、STATUS、WORKLOG和session log，说明队友下一步如何复核。
