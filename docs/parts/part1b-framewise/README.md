# Part 1-B：Depth Anything V2 逐帧基线

状态：**正式70帧GPU推理及服务器/本地产物审计PASS**；同源并排与AI静态检查完成，已记录一名用户主观视频反馈，报告整理待。[证据](../../../results/part1b-framewise/README.md)。本方法逐张独立预测相对深度，用于和视频模型比较时间一致性，不把输出当米制深度。

## 固定配置

| 项目 | 配置 |
|---|---|
| 模型 | 官方 Depth Anything V2-Small / ViT-S |
| 源码 commit | `a561b849ebae10a6f5ef49e26c83cbbcd36c71bf` |
| 输入设置 | `--input-size 518 --max-res 640`，实际网络尺寸另行记录 |
| 推理 | CUDA，逐帧；现有脚本 FP32 |
| 权重 | `checkpoints/depth_anything_v2_vits.pth`，99,218,434 字节 |
| 权重 SHA-256 | `715fade13be8f229f8a70cc02066f656f2423a59effd0579197bbf57860e1378` |

源码由 [upstream_source.py](../../../scripts/upstream_source.py) 固定下载及验证。安装和故障处理见 [环境](../../setup/README.md)。

## 正式帧数与新入口（2026-11-11）

用户转述老师答复：超过100帧取前100，不足100帧取全部。因此指定过山车正式取全部70真实源帧；不补帧、不换视频。[规则/证据边界](../../../assets/video/course_protocol_20261111.json)明确为用户转述，未独立查看教师原文。

新入口 `shared_video_frames.py` 已一次性完整扫描70帧并保存同一批RGB PNG；`course_video_infer.py --method dav2` 强制manifest SHA、PNG文件/像素hash、固定DAV2源码和权重hash。2026-11-12正式输出70张有限float32及固定色标视频，原始浮点已下载，双端审计完全一致。[统一命令](../video-comparison.md)、[输入证据](../../../results/video-inputs/README.md)。

两模型正式读取相同PNG及顺序/FPS，不各自在不同平台重新解码；DAV2将共享RGB转回官方API要求的BGR，再用原 `infer_image`，保持FP32。记录预热、同步高层推理时间、实际tensor、精度、峰值与GPU并发；不把双目CPU和单目GPU时间直接比较。

## 冻结旧入口：仅保留历史复现

`framewise_baseline.py` 与 `run_stage1b_server.sh` 按原字节保留；旧入口仍固定视频路径，记录但不强制全部源/权重预期hash，旧 `--pilot-70` 仍是pilot。这些历史限制不再代表课程当前帧数规则，**不要通过修改旧脚本/改名旧输出把pilot当正式结果**。新正式70帧使用上述新入口和新输出目录。

新入口保存原始float32 NPZ、输入/协议副本、固定全段色标视频、summary/status、环境、实际网络输入及计时/显存；审计使用 `audit_course_video.py`。模型推理成功后还需同源双模型比较和具体失败例复核，不能由准备状态直接标Part1-B完成。

## 当前证据及验收

[单帧证据](../../../results/part1b-framewise/README.md) 来自用户提供的服务器日志：0.0626 s/frame、0.40 GiB allocated；只处理 1 帧，预览尚未取回。这不是正式70帧稳定速度，也不能代替完整视频质量审查。

- [x] CUDA 单帧推理通过；xFormers 缺失可使用官方 fallback。
- [x] 正式70帧口径、完整扫描及共享PNG manifest，严格输入/权重/源码CPU预检。
- [x] 完整预测、固定色标视频、性能和环境记录；非独占，详见正式结果限制。
- [x] 与Part2-B同源并排、全部静态联系表及局部变化/局限记录。
- [x] 一名用户的主观视频观感已独立归档。
- [ ] 报告结果段落与案例图注整理。

下一步：不重跑已审计DAV2/VDA；按[比较结果](../../../results/video-comparison70/README.md)整理已记录的主观结论与报告案例图注。原素材70帧事实与老师澄清的数量规则均保留。

2026-11-15[用户视频反馈](../../../results/video-comparison70/human_review_20261115.json)：DAV2闪烁比VDA频繁，重叠物体处尤明显；VDA变化更平稳；远处树木可辨但不清晰。限于本片段主观观察，用户未给精确帧号，树木问题未明确归属某方法，无量化稳定性或GT精度结论。原始预测/summary与早先AI静态记录保持原样。
