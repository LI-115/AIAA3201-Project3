# 已有结果索引

这里是可入Git的小型证据，不是完整原始实验输出。数值未因迁移改写；路径规范化及hash见 [export provenance](../assets/export_provenance.json)。未来方法使用独立结果目录，不覆盖已冻结证据。

| 目录 | 完成程度 | 包含内容 |
|---|---|---|
| [part1a-stereo](part1a-stereo/README.md) | 全15场景完成 | summary、CSV、环境、场景配置/指标、总览 |
| [part1b-framewise](part1b-framewise/README.md) | 正式70帧推理/双端审计PASS | 预测/环境/资源小型证据及历史单帧日志 |
| [part2a-nyu](part2a-nyu/README.md) | dev795/test654完成且独立重算 | summary、逐图CSV、审计、冻结、各3张预览 |
| [video-inputs](video-inputs/README.md) | 正式70帧准备/CPU预检完成 | 老师澄清来源、共享PNG清单、模型资产预检；无正式模型结果 |
| [part2b-video](part2b-video/README.md) | 正式70帧推理/双端审计PASS；历史smoke保留 | 固定资产、summary/输入hash/窗口、双端审计及解码差异、CPU/GPU预览；用户主观视频反馈已记录，报告整理待 |
| [video-comparison70](video-comparison70/README.md) | 同源70帧比较I/O及AI静态检查完成 | 性能观察、固定色标并排预览、有限局部外观/细节案例；用户主观视频反馈已记录 |
| [part3-diagnostics](part3-diagnostics/README.md) | dev795 诊断完成 | 固定规则、距离和 GT 跳变带统计、六个案例 |
| Part 3 Direction C | 已选参、冻结并完成完整测试 | [固定配置初试](part3-improvement/dev795_edge_pilot_20261119/README.md)、[dev795 局部细化](part3-improvement/dev795_local_edge_20261120/README.md)、[冻结后 test654](part3-improvement/test654_local_edge_20261120/README.md) |
| [背景虚化](application/background_blur_20261120/README.md) | 3 个同焦点开发案例已渲染并检查 | 设置、图像差值及产物哈希；原尺寸 PNG 在忽略目录 |

[2026-11-15存储保全](preservation/20261115/README.md)：已有本地大文件核验、服务器独有小文件补备份及环境规格；未执行删除，非全home/完整环境备份。

完整视差、深度、RGB帧、视频、数据和模型均在本地/服务器忽略目录。获取方式见 [数据](../docs/data/README.md) 和本机LOCAL_CONTEXT。只运行仓库轻量核验不会重新计算GPU结果；完整NYU数值审计需要原始浮点预测及数据。
