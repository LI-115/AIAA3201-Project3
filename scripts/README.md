# 脚本索引

所有命令在仓库根目录执行。14份原实验脚本按字节迁移，hash见 [export_provenance](../assets/export_provenance.json)。改进与适配使用新文件，保留已核验基线。

| 脚本 | 作用 | 资源 / 说明 |
|---|---|---|
| prepare_middlebury.py | 官方trainingQ下载/核验/提取 | 网络、CPU |
| stereo_baseline.py | 15场景StereoSGBM | CPU、数据 |
| check_stereo_protocol.py | PFM/几何/有效支持检查 | CPU、合成小输入 |
| upstream_source.py | 固定DAV2官方源码 | 网络或已有核验源码 |
| setup_framewise_server.sh | Python3.10/Torch CUDA/DAV2环境 | Linux GPU、网络 |
| framewise_baseline.py | DAV2单帧/100帧、原始输出/预览 | CUDA、固定素材，70帧不足会拒绝 |
| run_stage1b_server.sh | 服务器运行封装 | smoke-only安全入口；默认100帧受素材阻塞 |
| check_framewise_io.py | 帧序/FPS/短片拒绝/固定色标 | CPU、合成视频 |
| unidepth_assets.py | UniDepth源码/模型/NYU哈希检查 | stdlib，完整输入按选项 |
| setup_unidepth_server.sh | 在framewise父环境上配置UniDepth | Linux GPU、NYU和已准备资产 |
| nyu_protocol.py | 数据划分、轴序、固定评价 | NumPy/scipy/h5py等 |
| unidepth_nyu_eval.py | 冻结RGB-only官方推理与评价 | CUDA、UniDepth、NYU |
| check_nyu_protocol.py | 划分/crop/指标/失败规则检查 | CPU、合成小输入 |
| audit_nyu_results.py | 完整浮点预测独立数值复核 | CPU、数据/预测/bundle清单 |
| prepare_unidepth_assets.py | **新增**：官方固定下载或原项目核验导入 | stdlib、curl或本地资产 |
| verify_repository.py | **新增**：链接/hash/精简表格/入库范围核验 | stdlib，无GPU/完整数据 |

完整命令和验收见 [各部分](../README.md)。CI只做CPU协议和归档一致性检查，不运行GPU模型或下载完整课程数据。VDA、改进和应用runner目前尚不存在。
