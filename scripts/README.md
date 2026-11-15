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
| vda_assets.py | VDA固定归档/47文件/权重严格校验和准备 | stdlib、curl；不覆盖不匹配文件 |
| setup_video_env.sh | 独立Python3.12视频环境 | 本地CPU及Linux/CUDA12.1已执行 |
| video_inputs.py | 显式视频hash、真实源RGBhash及官方窗口审计 | CPU；供新入口复用 |
| vda_smoke.py | 官方离线Small单/双窗口smoke、NPZ/视频/状态 | 仅1/23/32帧，不能标正式完成 |
| audit_vda_smoke.py | 重开浮点、MP4；严格视频解码或显式精确PNG模式 | CPU；默认视频模式仍严格拒绝跨平台RGB不匹配 |
| export_video_audit_frames.py | 在原解码环境导出匹配推理hash的无损源/缩放RGB | CPU；仅事后审计，不重跑模型，不是正式共享推理入口 |
| check_video_contract.py | 严格hash/短片/RGB/填充/入库smoke证据检查 | CPU合成视频及小型归档，无Torch/下载 |

完整命令和验收见 [各部分](../README.md)。CI只做CPU协议和归档一致性检查，不运行GPU模型或下载完整课程数据。VDA仅smoke入口已实现，正式70帧新入口已实现并CPU预检通过，正式70帧GPU及双端审计已完成；改进和应用runner尚未实现。

新课程帧数规则入口（原冻结脚本保留）：

- `shared_video_frames.py`：完整扫描并取min(N,100)，持久PNG及严格清单。
- `course_video_infer.py`：DAV2/VDA共用同一PNG与manifest SHA，严格资产校验；CPU validate-only与正式70帧GPU已执行并审计。
- `audit_course_video.py`：共享PNG、浮点、色标及视频审计；合成夹具及两模型正式70帧双端产物审计通过。
- `check_shared_video_frames.py`：短片/100/101、缺失/篡改/重复、非有限预测等CPU检查，已加入CI。

正式命令见 [统一说明](../docs/parts/video-comparison.md)。

2026-11-12补充工具：

- `package_shared_video.py`：白名单可重现USTAR传输包，防Mac AppleDouble混入PNG清单。
- `watch_gpu_idle.py`：只读NVML采样门禁，无未知compute PID、0%利用率、显存阈值及稳定采样；不保证独占、不终止任务。
- `compare_course_video.py`：先审计两方法同源结果，再输出同步三列视频/全帧联系表和描述性分布，非质量指标。

- `audit_local_preservation.py`：只读清点既有本地输出/报告并与冻结SHA核对，记录读取期间变动、拒绝覆盖旧清单；不重新评价GT、不访问服务器、不复制或删除文件。实际远端补备份范围见[存储证据](../results/preservation/20261115/README.md)。

2026-11-15中期诊断（完成后停止，不自动接续改进）：

- `diagnose_nyu_dev.py`：只接受完整冻结dev795，CPU只读已有预测，按预声明规则生成深度/跳变带/符号偏差统计、固定案例和图表。无Torch/推理/拟合/搜索；依赖requirements-diagnostics.txt。
- `check_nyu_diagnostics.py`：合成区域/端点/失败规则及精简诊断档案核验，已加入CI；不读取完整数据/预测。

实际命令与范围见[诊断索引](../results/part3-diagnostics/README.md)。
