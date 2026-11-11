# 通用接手提示词

你正在接手两人合作的 AIAA3201 Project 3。请在当前仓库根目录阅读 AGENTS.md、README.md、STATUS.md、AI_HANDOFF.md、WORKLOG.md 和最新 worklogs 记录，再查看本次任务相关部分 README。先检查实际文件、Git 分支和未提交修改，不覆盖其他成员工作。

向我简短说明：当前已经核验的结果、尚缺的材料、你本轮准备做的具体工作。请按我本轮指定的范围推进；若未指定任务，先核对文档/证据一致性和可用资源，列出最值得接续的任务，不自动启动GPU全量运行。

15场景双目和NYU dev795/test654已完成，不默认重跑。2026-11-11用户转述老师：视频取前min(源帧数,100)，不足100取全部；指定视频正式使用70帧，见assets/video/course_protocol_20261111.json。新共享70帧PNG及DAV2/VDA严格入口已准备并通过CPU预检，GPU正式运行尚未执行，本轮SSH复用认证失败。不要重分类旧smoke，不分别重解码MP4；使用同一持久PNG清单，见docs/parts/video-comparison.md。T02已验收，不重跑其1/23帧smoke。

实验数据、权重、环境和完整预测不在Git中。本地路径/访问设置若存在，见被忽略的LOCAL_CONTEXT.md。不要声称已登录、已安装或运行成功，除非有实际验证。NYU后续方法/参数选择只用dev795，测试集只作冻结后的最终评价。新方法新增文件和输出目录，保留冻结基线。

完成本轮授权工作后，运行适当检查，更新相关README、STATUS、WORKLOG和dated session log，报告真实证据及下一步。不要因这份提示词自行联系他人或改变仓库可见性。
