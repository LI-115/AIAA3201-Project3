# 报告、演示与提交

用户提供的通用 Canvas 通知要求上传一个 ZIP。按 Project 3 专项指引，外层包包含 CVPR 报告 PDF 和 `depth_results.zip`，内层包含视频比较及深度应用。摘要末尾提供公开 GitHub 链接，ZIP 内无代码。截止为 2026-12-11 23:59。已生成 [Canvas 提交 ZIP 与验收记录](../../../worklogs/2026-12-11-canvas-final-submission-zip.md)。下文保留较早课程说明及历史记录。

[英文最终报告初稿、PDF 和编译说明](../../../reports/final/README.md)已完成，6 页正文和 1 页文献。待作者复核。

[深度结果提交包及验收记录](../../../worklogs/2026-12-11-depth-results-submission-package.md)已完成。取包路径为 `outputs/submission/depth_results.zip`，Canvas 提交待办。

答辩准备：[16个中英问题与参考回答](../../../reports/midterm_video/MIDTERM_QA.md)，对应第6版，区分已完成实验、局限和未实施计划。

最新：已交付[10页评论小修v6](../../../reports/midterm_video/PPT_REVIEW_FIXES.md)，补方法原理、双目左右输入、UniDepthV2后处理对象/输入、指标和裁剪框说明；[新讲稿](../../../reports/midterm_video/NARRATION_REVIEW_EN.md)计划4:40，方法40秒，结尾75秒。最终顺序入页视频播放通过，试讲/录音/成片/提交待。以下为较早版本记录。

状态：中期视频内容方案/分镜及英文旁白草稿已整理，[入口](../../../reports/midterm_video/CONTENT_PLAN.md)。[8页英文PPT初稿](../../../reports/midterm_video/PPT_DRAFT.md)已完成，含可编辑图表、旁白备注和嵌入视频；实际PowerPoint显示/正常及慢放已检查。录音、成片与提交尚未完成，成员署名待补。用户本轮提供中期要求：2026年11月17日（周二）中午12:00前，每组经Canvas交≤5分钟视频；原文未标语言/时区，未独立访问Canvas。最终项目的版本/截止日期/AI披露等仍待核对。

## 本次中期要求与内容方案

按用户提供文本，重点是Current Approach、Baseline Implementation、Visualization and Preliminary Results、Future Improvements；不要求完整或新颖解法。计划8段共4分40秒，约71%时间呈现结果/诊断画面，讲到T04诊断为止，实际改进留作未来。详见[分镜](../../../reports/midterm_video/CONTENT_PLAN.md)、[旁白草稿](../../../reports/midterm_video/NARRATION_EN.md)及[要求来源](../../../reports/midterm_video/requirements_20261115.json)。

## 最终项目已知材料要求

- CVPR 模板 6–8 页正文，参考文献不计页数；[官方模板](https://github.com/cvpr-org/author-kit)。
- 最终公开 GitHub 仓库，摘要末尾提供仓库链接；仓库已公开，报告摘要中的提交分支链接已在未登录浏览器验证。
- README 说明数据获取、环境、运行、评价和结果。
- `depth_results.zip` 包含视频比较、应用展示等；精确文件名/体积/提交位置以最新 Canvas 为准。

## 建议内容组织

| 内容 | 从哪里取证 | 尚需补充 |
|---|---|---|
| 问题与方法关系 | [总 README](../../../README.md)、课程要求 | 两人组织论述和引用 |
| 双目基线 | [Part 1-A](../part1a-stereo/README.md) | 遮挡/低纹理案例分析 |
| 米制单目基线 | [Part 2-A](../part2a-nyu/README.md) | 协议说明、表格、误差解释 |
| 视频比较 | [Part 1-B](../part1b-framewise/README.md)、[Part 2-B](../part2b-video/README.md) | 正式同源70帧与用户主观反馈已完成；中期按方案展示 |
| 一个改进 | [Part 3](../part3-improvement/README.md) | 用已冻结的测试表、消融和带外退化结果写评价段 |
| 应用 | [MoGe-3 同焦点虚化](../../../results/application/moge3_calibration_blur_20261210/README.md) | 三组原始和校准对照已打包并解压核验 |
| 复现与贡献 | [WORKLOG](../../../WORKLOG.md)、[协作](../../collaboration/README.md) | 最终人员署名、实际贡献和 AI 披露 |

Related Work 按既有课程工作线覆盖 SGM、KITTI、DPT、Depth Anything、Depth Anything V2、UniDepth、Depth Pro、UniDepthV2、RAFT、Video Depth Anything；实现只选 UniDepthV2 不意味着可忽略课程阅读清单。引用数据集、官方代码、权重以及实际使用的额外组件，逐项核对最新课程文档。

## 最终复核清单

- [ ] 版本/截止日/组员署名确认；正文页数和匿名/实名要求正确。
- [ ] 每个主结论对应实际产物；没有把 smoke、计划或不同平台计时混作完成结果。
- [ ] 指标单位、有效区域、crop、聚合、数据划分与精度全部披露。
- [ ] 视频min(源帧数,100)口径、来源及选择方式、模型对照和显示映射可追溯。
- [ ] 改进已冻结且测试不参与选参，负面结果和失败例保留。
- [ ] 从干净 clone 完成 CPU 检查，并按条件复现代表任务；不声称此次已完成干净 GPU 复现。
- [ ] 私有访问配置完成；临近最终提交时由仓库所有者按课程要求决定公开，检查材料使用条件。
- [ ] 报告链接、演示播放、zip 内容、提交回执逐项核验。

本仓库只记录真正发生的人工/AI贡献；历史工作根据证据重建，不捏造当时作者或 Git 提交。
