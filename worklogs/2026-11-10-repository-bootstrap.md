# 2026-11-10 · 协作仓库初建

- 执行：用户LI-115提出需求；Codex在本地整理，人工尚需最终内容审阅。
- 队友账号：用户提供zzeng748；A/B分工仍为建议，未绑定姓名。
- 工作时间：2026-11-10，Asia/Singapore，精确开始时间未记录。
- 分支：main；创建后的commit以Git实际历史为准。

## 目标和改动

保留原完整实验目录，在独立目录创建可共享仓库。14个原始脚本按字节复制，固定基线不改动；导出指标、配置、审计和少量预览，证据中的机器绝对路径转换为相对路径，原/新哈希记录在assets/export_provenance.json。

新增七部分README、环境/数据/协作说明、状态和工作记录规范、AGENTS、AI_HANDOFF、五份任务提示词。新增固定UniDepth资产准备器，兼容原安装器隐藏bundle清单；补充无GPU的仓库核验和CI。未在此次整理中运行任何GPU模型，不重跑已完成基线。

## 核验与发布

在已有Python3.12 CPU环境中执行，未修改原环境：

| 实际命令（解释器按可用环境指定） | 结果 |
|---|---|
| python scripts/check_stereo_protocol.py | PASS：单位、掩码、覆盖率、PFM行序/字节序/scale |
| python scripts/check_nyu_protocol.py | NYU_PROTOCOL_OK：恒等/尺度误差、crop/range/δ1/失败处理 |
| python scripts/check_framewise_io.py | PASS：帧序/数量/FPS/缩放/短片拒绝/固定色标/编码后解码 |
| python3 scripts/verify_repository.py | 121候选文件、150本地链接、14脚本及46导出hash通过；双目/NYU紧凑表格一致 |
| python3 scripts/prepare_unidepth_assets.py --local-project <原项目> | 实际导入成功，192源码文件及模型核验；再次运行通过幂等检查，20个bundle条目通过 |
| 准备器错误输入检查 | 不匹配已有文件与越界路径被拒绝，原文件未被覆盖 |
| Python compile / bash -n | 全部Python及3个shell入口语法通过 |
| git check-ignore | LOCAL_CONTEXT、源码、权重、隐藏bundle清单均被忽略 |

轻量表格检查不等于再次读取完整预测；当前沿用此前已经通过的全量独立审计。准备器网络下载路径未在本轮实际执行，本地核验导入路径已执行。文档复核还明确了DAV2现有runner只记录源/权重hash、不强制固定值，未来正式入口应补齐严格校验；原冻结代码保持不变。

发布核验已完成：

- 首次提交 `d96015beafa62b4b9fb6af138854d10495a00968`，已推送至远端main，`git ls-remote`与本地HEAD一致。
- GitHub仓库：[LI-115/AIAA3201-Project3](https://github.com/LI-115/AIAA3201-Project3)，API确认`PRIVATE`、默认分支`main`。
- [首次GitHub Actions](https://github.com/LI-115/AIAA3201-Project3/actions/runs/42783448143)全部成功：Ubuntu/Python3.12安装requirements-checks并运行三项CPU协议检查及仓库核验。
- 从首次提交建立不含LOCAL_CONTEXT、third_party或隐藏bundle清单的干净clone，四项CPU检查再次通过；使用已有解释器，此本地干净clone检查不代表重建了本地依赖，但GitHub CI确实重新安装了固定依赖。
- 已向`zzeng748`发送协作者邀请，权限`write`，邀请ID`342619918`；随后查询仍是待接受。未把A/B分工绑定到具体成员，未配置强制分支保护。
- 本次日志/状态补充将作为后续真实提交，不回填成历史commit。

## 限制和下一步

新Linux环境完整安装未重新执行；GPU结果证据来自已有原项目。Git不含完整数据/权重/预测。视频100帧仍待素材/课程范围确认；VDA、Part3、应用和报告未完成。下一位AI从docs/ai选择当前授权任务，先准备视频环境或仅开发集诊断，不默认重跑冻结实验。
