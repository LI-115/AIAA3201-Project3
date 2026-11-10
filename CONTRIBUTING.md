# 两人协作流程

先读 [状态](STATUS.md)、自己负责部分的 README 和 [工作记录](WORKLOG.md)。新 AI 还须读 [AI_HANDOFF](AI_HANDOFF.md)。

## 分支与改动

```bash
git switch main
git pull --ff-only
git switch -c feat/video-baseline
# 修改并检查后
git add <本次相关文件>
git commit -m "feat: add pinned video baseline setup"
git push -u origin feat/video-baseline
```

分支使用 `feat/`、`fix/`、`docs/`、`analysis/`。同一段代码同一时间指定一个负责人；另一人主要审查协议、产物和结论。提交前先看 `git diff`，保留队友已有改动。通过 PR 说明问题、修改、验证、结果限制和相关任务 ID；建议由另一位成员复核后合并，当前不声称已配置强制分支保护。

## 每次工作必须留下的记录

1. 在 `worklogs/YYYY-MM-DD-主题.md` 写实际做了什么、操作者/AI 辅助情况、命令、版本、产物路径、验证和未解决问题。
2. 在 [WORKLOG.md](WORKLOG.md) 加索引，更新 [STATUS.md](STATUS.md) 的任务状态。
3. 完成接口或运行方式改变时更新对应 README；更新相关结果须明确区分原始基线和新增实验。
4. 不把计划写成已执行。服务器输出只有用户粘贴日志时，标记证据级别；拿到预测并复算后才能升级为产物已核验。

## 结果和数据

完整原始预测保留在服务器/本地 `outputs/`。Git 仅保存逐图指标、汇总、配置、哈希、审计和少量预览。新增实验用新目录和新 run ID，不覆盖已冻结基线。提交 `.env`、凭据、服务器访问配置或课程原始资料前先停止；这些本来应在本机未跟踪文件中。

改指标代码需用已知答案样例核对，必要时以新协议另报结果。NYU crop/range/aggregation 不能为提高分数而改动。参数搜索仅使用开发集，禁止逐测试图尺度拟合或利用测试误差选择改进。

## 检查

```bash
.venv/bin/python scripts/check_stereo_protocol.py
.venv/bin/python scripts/check_nyu_protocol.py
.venv/bin/python scripts/check_framewise_io.py
.venv/bin/python scripts/verify_repository.py
```

GPU 代码还需在服务器做最小实际验证并记录，CI 通过不能代替 CUDA 推理成功。新模型环境与既有环境分开，不改共享 Conda base。
