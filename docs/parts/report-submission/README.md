# 报告、演示与提交

状态：尚未形成最终报告或提交包。最新 Canvas 版本、确切截止日期、展示场次和 AI 使用披露要求待两人核对；不要把历史学期标题当最终截止日。

## 已知材料要求

- CVPR 模板 6–8 页正文，参考文献不计页数；[官方模板](https://github.com/cvpr-org/author-kit)。
- 最终公开 GitHub 仓库，摘要末尾提供仓库链接；当前按用户要求设私有，最终公开是待办，不自动更改可见性。
- README 说明数据获取、环境、运行、评价和结果。
- `depth_results.zip` 包含视频比较、应用展示等；精确文件名/体积/提交位置以最新 Canvas 为准。

## 建议内容组织

| 内容 | 从哪里取证 | 尚需补充 |
|---|---|---|
| 问题与方法关系 | [总 README](../../../README.md)、课程要求 | 两人组织论述和引用 |
| 双目基线 | [Part 1-A](../part1a-stereo/README.md) | 遮挡/低纹理案例分析 |
| 米制单目基线 | [Part 2-A](../part2a-nyu/README.md) | 协议说明、表格、误差解释 |
| 视频比较 | [Part 1-B](../part1b-framewise/README.md)、[Part 2-B](../part2b-video/README.md) | 完成min(源帧数,100)规则下的正式同源对照（本片70帧） |
| 一个改进 | [Part 3](../part3-improvement/README.md) | 假设、消融、最终测试、失败例 |
| 应用 | [应用 README](../application/README.md) | 固定设置的演示 |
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
