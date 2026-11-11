# 已有结果索引

这里是可入Git的小型证据，不是完整原始实验输出。数值未因迁移改写；路径规范化及hash见 [export provenance](../assets/export_provenance.json)。未来方法使用独立结果目录，不覆盖已冻结证据。

| 目录 | 完成程度 | 包含内容 |
|---|---|---|
| [part1a-stereo](part1a-stereo/README.md) | 全15场景完成 | summary、CSV、环境、场景配置/指标、总览 |
| [part1b-framewise](part1b-framewise/README.md) | 单帧用户日志 | smoke证据，非100帧 |
| [part2a-nyu](part2a-nyu/README.md) | dev795/test654完成且独立重算 | summary、逐图CSV、审计、冻结、各3张预览 |
| [video-inputs](video-inputs/README.md) | 正式70帧准备/CPU预检完成 | 老师澄清来源、共享PNG清单、模型资产预检；无正式模型结果 |
| [part2b-video](part2b-video/README.md) | CPU及CUDA FP16 / 518的1/23帧smoke；正式70帧待运行 | 固定资产、summary/输入hash/窗口、双端审计及解码差异、CPU/GPU预览；不代表正式质量或性能验收 |

完整视差、深度、RGB帧、视频、数据和模型均在本地/服务器忽略目录。获取方式见 [数据](../docs/data/README.md) 和本机LOCAL_CONTEXT。只运行仓库轻量核验不会重新计算GPU结果；完整NYU数值审计需要原始浮点预测及数据。
