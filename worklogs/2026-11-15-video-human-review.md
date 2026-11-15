# 2026-11-15 · 用户视频主观复核反馈

- 执行者 / GitHub账号：当前用户提供主观观感，Codex整理归档；未将A/B标签绑定到成员。
- AI辅助工具与人工复核：人工反馈直接来自本聊天；Codex读取仓库并校验视频SHA，未独立进行动态复评。
- 任务ID / 分支 / commit：T03定性复核 / docs/video-human-review / 起点01c1e81；基于chore/storage-preservation，新提交见Git。
- 工作开始/结束与时区：2026-11-15，Asia/Shanghai；记录日期不代表已知的精确播放时间，提交/CI时间以Git为准。

## 目标和改动

用户补回人工视频观感，将它独立追加为可复核的定性证据与报告文字，更新当前状态/相关README/交接。不开展NYU改进、不重跑视频，不把反馈扩大为第二成员评价或量化性能结果。

接手时实际分支为chore/storage-preservation，工作区干净，头01c1e81；PR #2以feat/vda-preparation为base、PR #1以main为base，均为Draft。另建docs/video-human-review，保留11月15日已有存储保全代码/证据和所有原实验产物。

## 输入与关键命令

三列比较文件：outputs/course_video_comparison_20261112/rgb_dav2_vda.mp4。以stdlib hashlib重新读取文件，SHA与既有results/video-comparison70/summary.json记录一致：1887a5aa761da248bf9c9927949e09fa90a557d62ba988604ee1dec578be0caf。未重新解码/评价/推理；面板标签由既有输出确定为左RGB、中DAV2、右VDA。

用户原话及结构化记录见[human_review_20261115.json](../results/video-comparison70/human_review_20261115.json)：DAV2闪烁更频繁，重叠物体时尤其明显；VDA较平稳；远处树木可辨但不够清楚。

## 证据与核验

只将用户明确提供的观感归于用户；未给精确帧号、播放设置、重复次数或完整片段覆盖范围，因此不推定这些信息。远树问题也未明确属于某个方法。“闪烁频繁”是主观表述，没有Hz或光流指标；“可辨认”不是检测评分，不证明GT距离正确。

新记录包含源视频SHA、面板映射、原话、报告定性段落与限制。11月12日static_review.json和全部运行summary/status保留原字节，视觉验收false表示当时状态；新反馈不回写历史。14冻结脚本、46历史JSON、已有存储保全文件/指标均不修改。

本轮实际检查与结果在执行后追加于下方。

## 结论、限制与下一步

已补齐一名用户的主观视频反馈；可在报告中表述“本片段中VDA变化较平稳，DAV2在物体重叠处闪烁更明显，远树细节仍有限”。结论限于此片段的一名观察者，不能推广为整体模型优胜或定量精度提升。

下一位整理Part1/2结果段落与图注，区分用户未定位帧号的动态观感和AI先前20–22/45/69等静态案例。T04可用已有dev795预测开展诊断；不等待额外GPU、不重跑已通过基线、不用test654选方案。本轮没有登录服务器、删除文件或改动存储保全内容；另一成员可独立复核，尚未记录第二人反馈。

## 本轮实际检查结果

- `envs/video/bin/python scripts/verify_repository.py`：PASS，247候选文件、339本地链接、14冻结脚本、46历史JSON hash；仅归档一致性检查，无数据重评。
- `git diff --check`：PASS。
- stdlib检查新反馈JSON原话/证据范围、视频SHA引用；与01c1e81的Git对象逐字节比对static_review及两模型/比较原summary，全部一致；diff不涉及scripts/assets/results-preservation，PASS。
- 本轮只提交文档与新定性记录，无需重跑模型或为文档修改新增模型测试。新分支以chore/storage-preservation为base，避免将前两个Draft PR的既有内容混入本次差异；GitHub最终头/CI以PR检查项为准。
