# VDA 正式运行与历史smoke证据

**2026-11-12正式70帧推理及双端审计PASS**，见[正式summary](formal70_20261112/summary.json)、[服务器审计](formal70_20261112/audit_server.json)、[本地审计](formal70_20261112/audit_local.json)、[归档SHA/转换](formal70_20261112/archive_provenance.json)和[同源比较/AI静态检查](../video-comparison70/README.md)。2026-11-15已记录[用户主观视频反馈](../video-comparison70/human_review_20261115.json)，报告整理待。以下保留T02历史CPU/CUDA 1/23帧smoke原标签，不重分类或覆盖旧证据。 输入均为指定官方过山车的开头真实源帧，源 SHA 为 `7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8`，未替换视频。原素材仍只有70帧。

## CUDA FP16 / 518（本轮新增）

独立Linux Python3.12.16、Torch2.5.1+cu121 / torchvision0.20.1+cu121、CUDA12.1 / RTX A6000，无xFormers，官方fallback。模型runner与原CPU准备阶段同版；23帧GPU开始于2026-11-10 23:28:20（Asia/Shanghai）。

| 项目 | 1真实帧 | 23真实帧 |
|---|---|---|
| 原始RGB / 模型前缩放 | 540×960 / 360×640 | 相同 |
| 实际网络BTCHW | 1×32×3×518×924 | 2个同尺寸窗口 |
| 精度 | FP16 autocast / FP32输入与参数 | 相同 |
| 原始输出 | 1×360×640 float32，全有限 | 23×360×640 float32，全有限 |
| MP4帧数 / FPS | 1 / 24 | 23 / 24 |
| 峰值allocated / reserved | 7.6270 / 11.640625 GiB | 7.8257 / 11.640625 GiB |
| 服务器严格原视频审计 | [PASS](cuda_fp16_1/audit_server.json) | [PASS](cuda_fp16_23/audit_server.json) |
| 本地精确PNG输入/浮点/MP4审计 | [PASS](cuda_fp16_1/audit_local_exact_png.json) | [PASS](cuda_fp16_23/audit_local_exact_png.json) |

- 运行证据：[1帧summary](cuda_fp16_1/summary.json)、[23帧summary](cuda_fp16_23/summary.json)、[23帧真实源清单](cuda_fp16_23/frame_manifest.json)、[窗口](cuda_fp16_23/window_plan.json)、[环境](cuda_fp16_23/pip_freeze.txt)。内部各补31尾帧，真实源帧不增。
- [资源与协调记录](gpu_resource_context.json)：用户明确确认协调，串行运行，前后GPU478MiB/0%，其他常驻服务未改动；不声称独占。无warmup，约2.76/3.50s整次冷infer耗时仅归档，不作稳态性能或架构比较。
- [跨平台解码观察](decoder_comparison.json)：同视频SHA在Mac/Linux的RGB字节不同；对1帧的原Mac视频重解码审计曾严格失败。23帧对比最大通道差5/255，平均约94.49%像素有至少一通道不同，两边均显示OpenCV4.12/FFMPEG，未归因底层原因。
- [无损输入导出](exact_input_export.json)：服务器重新解码的23对源/缩放RGB均匹配**原推理**hash，保存并读回PNG严格相等。本机下载全部46PNG，校验文件及像素字节hash后明确使用 `--decoded-input` 模式PASS；不等于Mac原视频重新解码PASS，不放宽hash，不重跑GPU。
- [GPU归档来源/转换hash](gpu_archive_provenance.json)：除pip freeze中torch/torchvision的机器本地wheel URL转为同版 `==` pin外，按字节复制；原/归档hash均保留，wheel SHA见 [安装记录](../../assets/vda/linux_cuda121_install.json)。无机器连接/账号路径入库。

完整NPZ、MP4、原始GPU快照和46张输入PNG均留忽略outputs/downloads；本地和服务器各保留副本。GPU预览0/11/22均已查看，可辨识轨道与支架；无视频GT，未做定量质量或稳定性验收。旧PNG导出仍是事后审计；2026-11-11新共享70帧正式入口已实现并CPU预检PASS，见 [新输入证据](../video-inputs/README.md)，正式GPU结果见本页开头。

![GPU默认518输入的第11帧smoke](cuda_fp16_23/preview_011.png)

## CPU FP32 小尺寸（早先本地阶段，保留原证据）

| 项目 | 1帧 | 23帧 |
|---|---|---|
| 原始RGB尺寸 / 缩放后 | 540×960 / 126×224 | 相同 |
| 实际网络BTCHW | 1×32×3×98×168 | 2个同尺寸窗口 |
| 官方内部尾部padding | 31 | 31 |
| 真实输出 / 视频帧数 | 1 | 23 |
| 浮点输出 | float32、全部有限 | float32、全部有限 |
| 视频FPS | 24 | 24 |
| 独立重读/解码审计 | [PASS](cpu1/audit.json) | [PASS](cpu23/audit.json) |

环境为 macOS arm64、Python3.12、Torch2.5.1 / torchvision0.20.1，`input_size=98 / max_res=224`，无xFormers，官方fallback。FP32运行虽记录了CPU默认autocast dtype为bfloat16，但 `autocast_enabled=false`，未使用混合精度。两次最终CPU smoke并行运行，冷启动耗时仅归档，不作为性能对照。

- [固定资产](../../assets/vda/manifest.json)：实际下载源归档和权重并核对；47文件固定清单。
- [1帧summary](cpu1/summary.json)、[输入清单](cpu1/frame_manifest.json)、[窗口](cpu1/window_plan.json)。
- [23帧summary](cpu23/summary.json)、[输入清单](cpu23/frame_manifest.json)、[窗口](cpu23/window_plan.json)、[色标](cpu23/normalization.json)、[环境](cpu23/pip_freeze.txt)。
- [归档来源及hash](archive_provenance.json)：运行元数据、环境及预览按字节复制，无路径转换；`audit.json`由独立审计器生成。
- [错误输入hash的实际失败状态](rejected_input_status.json)：首次手工命令误填hash，被推理前校验拒绝；随后使用已有核查值重跑。不是模型失败。

`audit_vda_smoke.py` 重新打开完整NPZ，核对float32/shape/有限性/索引/FPS/文件hash和固定显示范围；从源视频独立解码全部1/23真实帧，复核RGB原图与缩放图hash；完整解码输出MP4核对帧数/FPS。它不独立重新推理或评价模型质量。`check_video_contract.py`可在无Torch、无模型、无完整输出的CI上复核合成输入契约及此处小型证据。

已查看23帧中间预览，能识别RGB与深度、smoke标记，未做视频质量/稳定性验收。三张预览：[0](cpu23/preview_000.png)、[11](cpu23/preview_011.png)、[22](cpu23/preview_022.png)。

![CPU小尺寸smoke的第11帧](cpu23/preview_011.png)

完整NPZ与MP4仍在忽略的 `outputs/vda_smoke_cpu1_20261110_final` 和 `outputs/vda_smoke_cpu23_20261110_final`，不进Git。该CPU配置用于入口与时序路径验证，不能支持正式质量、速度、显存或100帧完成结论。早先本地阶段未取得服务器会话；其后的Linux/CUDA验收见上节，原CPU证据不改写。

接续命令与验收见 [Part 2-B](../../docs/parts/part2b-video/README.md)，具体命令、失败及基线保护检查见 [工作日志](../../worklogs/2026-11-10-vda-preparation.md)。

本轮CUDA命令、跨平台失败与接续见 [CUDA session log](../../worklogs/2026-11-10-vda-cuda-validation.md)。2026-11-11用户转述老师min(N,100)规则后，素材数量阻塞已解除；正式GPU两模型现已完成，见本页开头；不默认重跑。
