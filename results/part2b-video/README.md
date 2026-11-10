# VDA 本地准备阶段证据（2026-11-10）

**已实际运行 CPU FP32 小尺寸 1/23 帧 smoke；没有服务器 GPU 或正式 100 帧结果。** 输入均为指定官方过山车的开头真实源帧，源 SHA 为 `7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8`，未替换视频。原素材仍只有70帧。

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

完整NPZ与MP4仍在忽略的 `outputs/vda_smoke_cpu1_20261110_final` 和 `outputs/vda_smoke_cpu23_20261110_final`，不进Git。该CPU配置用于入口与时序路径验证，不能支持正式质量、速度、显存或100帧完成结论。本轮服务器免交互登录失败，Linux安装、CUDA FP16 / 518输入仍需实际验证。

接续命令与验收见 [Part 2-B](../../docs/parts/part2b-video/README.md)，具体命令、失败及基线保护检查见 [工作日志](../../worklogs/2026-11-10-vda-preparation.md)。
