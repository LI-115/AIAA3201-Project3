# 数据、模型和引用说明

本仓库中的 `scripts/` 为项目准备、封装、评价和验证代码；官方模型源码及权重按版本在运行目录下载，不包含在 Git 提交中。不要把仓库文档或自写代码的任何后续许可证扩展到上游权重与数据。

| 资源 | 官方来源 | 使用和记录 |
|---|---|---|
| Middlebury 2014 / Stereo v3 | https://vision.middlebury.edu/stereo/data/scenes2014/ | 仅 trainingQ 15 场景，记录下载哈希并引用数据集 |
| NYU Depth V2 | https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html | filled labeled depths、官方划分；按原站使用条件获取 |
| Depth Anything V2 | https://github.com/DepthAnything/Depth-Anything-V2 | 固定 commit；Small 权重来源见资产记录；遵循该版本 LICENSE 和模型卡 |
| UniDepth / UniDepthV2 | https://github.com/lpiccinelli-eth/UniDepth | 固定 commit 与 HF revision；上游源码注明 CC BY-NC 4.0，核对所用权重模型卡 |
| Video Depth Anything | https://github.com/DepthAnything/Video-Depth-Anything | 已固定官方离线relative Small，源码与Small权重Apache-2.0；捆绑组件保留各文件通知；版本见assets/vda/manifest.json；CPU及CUDA FP16 smoke，非正式100帧 |
| DAVIS 示例视频 | 上述视频仓库和 https://davischallenge.org/ | 源片段核验为 70 帧；不得把附带二值掩码当米制深度真值 |
| CVPR author kit | https://github.com/cvpr-org/author-kit | 最终报告模板，按课程指定年份与版本核对 |

`results/` 中少量预览由所引用数据生成，用于展示已记录实验；原始数据集应从官方渠道获取。引用不得只写“使用了 AI”。最终 Related Work 按课程要求覆盖 SGM、KITTI、DPT、Depth Anything、Depth Anything V2、UniDepth、Depth Pro、UniDepthV2、RAFT、Video Depth Anything 及实际使用的数据/组件。RAFT 文献要求不意味着本项目已经实现 RAFT。

AI 辅助开发需两位成员理解、复核并按课程规则披露。课程是否要求专门的 AI 声明、原始提示词或贡献表，当前未核对；后续记录实际使用情况，不编造既往记录。
