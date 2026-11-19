# 两人协作约定

GitHub：[LI-115/AIAA3201-Project3](https://github.com/LI-115/AIAA3201-Project3)，已创建并按用户要求设为私有。所有者 `LI-115`，队友账号由用户提供为 `zzeng748`。2026-11-10已发送`write`协作者邀请，最后查询仍待接受；队友登录自己的GitHub后接受通知中的邀请即可clone和推送分支。后续状态以GitHub为准，详见 [工作日志](../../WORKLOG.md)。

队友接手可先读[中文导读](../team_guide/README.md)或[6页PDF](../../output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf)，再查看STATUS与自己负责部分；导读区分数值结果、主观视频观感和未验证假设。

## 建议分工（尚待两人确认）

| 标签 | 责任范围 | 独立推进项 | 交付时复核人 |
|---|---|---|---|
| A | 视频基线、VDA 环境、素材证据、性能比较 | T01/T02，条件满足后 T03 | B |
| B | NYU 开发集诊断、一个改进、应用 | T04，随后 T05/T06 | A |
| 共同 | 文献、报告、演示、最终复现与贡献核对 | T07/T08 | 互审 |

A/B 是任务标签，当前没有把它们强行绑定到某位成员。确认后在本表填写对应 GitHub 账号。两人可并行准备视频环境和开发诊断；正式实验保持课程工作线与冻结协议。

## 主分支与任务分支（2026-11-19更新）

`main`作为两人查看当前已核验材料的统一入口，包含正式基线及明确标注的探索/负面结果。方法冻结和实验完成程度以结果/配置/日志为准，不由所在分支名称决定。

每项进行中的工作使用一个任务分支；同一任务的脚本、结果和文档修订放在一起，不为每次文档小改再叠新分支。阶段核验、审阅后及时同步main；提交历史、冻结哈希和工作日志保留过程证据。旧分支的清理与main更新分开，本轮没有批量删除分支。

## 分支和文件责任

主分支 `main` 保留可复查状态。建议任务分支 `feat/video-baseline`、`analysis/nyu-development`、`feat/depth-refinement`、`docs/report`。同一时间避免两人改同一 runner；开始时在 session log 写明占用文件，冲突时保留双方工作并共同处理。

```bash
git switch main
git pull --ff-only
git switch -c feat/video-baseline
# 实现、验证、写日志后
git add <本次变更的具体文件>
git commit -m "feat: prepare pinned video depth baseline"
git push -u origin feat/video-baseline
```

用 PR 汇报触发场景、最终行为、证据和限制，另一人审查方法及实际数值。不要把“AI 说没问题”当作复核。遇到已有未提交改动先辨认作者，不 reset、不覆盖、不擅自迁移环境。

## 共享服务器

共用 A6000，自己的代码/日志/输出使用各自目录。开跑前查看 GPU 和进程，提前协调独占计时窗口，记录是否有并发；不要终止对方任务或更改全局 Python。视频环境单独配置，避免影响已验证的 UniDepth / DAV2。

大文件使用双方约定的私有传输方式，记录文件名、字节数、hash 和用途。数据/权重/完整预测不以 GitHub issue 附件方式公开；Git 提交小型清单和摘要。私有连接位置写入各自被忽略的 `LOCAL_CONTEXT.md`。

## 每次工作留下什么

1. 更新 [逐次日志](../../worklogs/README.md)：实际执行者、AI工具、commit、命令、输出、核验、阻塞和下一步。
2. 更新相关部分 README 的状态及验收，必要时更新 [STATUS](../../STATUS.md)。
3. 在 [WORKLOG](../../WORKLOG.md) 添加简短索引。历史归档结果不就地改写；新方法新目录。
4. PR 说明哪些是实际执行，哪些是服务器返回日志，哪些是未来计划。

交给另一个 AI 时使用 [AI_HANDOFF](../../AI_HANDOFF.md) 和 [任务提示词](../ai/README.md)，只共享该任务必要的本地信息。
