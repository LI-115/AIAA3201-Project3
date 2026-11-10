# Part 1-B：Depth Anything V2 逐帧基线

状态：固定代码/权重、服务器单帧验证通过；**正式 100 帧未完成**。本方法逐张独立预测相对深度，用于和视频模型比较时间一致性，不把输出当米制深度。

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

## 现有命令

```bash
bash scripts/setup_framewise_server.sh
bash scripts/run_stage1b_server.sh --smoke-only
envs/framewise/bin/python scripts/framewise_baseline.py --frames 100 --output outputs/dav2_100_reproduction
```

最后一条是**满足素材条件后**的正式运行入口；当前官方视频只有 70 帧，程序会明确拒绝。默认 `run_stage1b_server.sh` 也会在单帧后检查 100 帧，并停止。历史 `--pilot-70` 仅是调试接口，当前主线不再安排它，不能作为完成证明。

当前脚本固定路径 `data/video/davis_rollercoaster.mp4`，会记录源哈希，但不强制核对已知官方视频哈希；权重哈希也主要用于记录。若课程允许更换素材，须以新入口显式接收视频路径/预期哈希、严格核验固定权重，建立同一份 100 帧清单，并记录许可；不能把改名替换当作完成来源核验。此适配尚未实现，原冻结脚本保留。

## 实验步骤与实现目标

1. 确定正式视频，完整解码确认至少 100 个源帧，保存课程说明和源哈希。
2. 保存前 100 帧的编号、时间戳、尺寸和 RGB 哈希；DAV2 与 VDA 消费同一帧清单。
3. 独立逐帧推理，记录 warmup、同步后的模型时间、输入 tensor、精度、GPU 峰值及并发。
4. 保存原始浮点预测及固定色标的视频，不逐帧归一化掩盖尺度波动。
5. 选择连续边缘、细物体、快速运动等时间片段，与视频模型并排观察；不将相对深度直接与米制 NYU 指标混算。

现有 runner 生成 `status.json`、`frame_manifest.json`、`rgb_frames/`、`depths.npz`、`metrics.json`、`normalization.json`、`rgb_depth.mp4`、少量比较图及 pip freeze。对照需核验解码帧数、顺序和帧率。

## 当前证据及验收

[单帧证据](../../../results/part1b-framewise/README.md) 来自用户提供的服务器日志：0.0626 s/frame、0.40 GiB allocated；只处理 1 帧，预览尚未取回。这不是 100 帧稳定速度，也不能代替完整视频质量审查。

- [x] CUDA 单帧推理通过；xFormers 缺失可使用官方 fallback。
- [ ] 正式素材与 100 帧 manifest。
- [ ] 完整预测、固定色标视频、性能和环境记录。
- [ ] 与 Part 2-B 同源帧对照及失败例。

下一步：与 [Part 2-B](../part2b-video/README.md) 协同准备，素材问题见 [核查报告](../../../reports/VIDEO_100_FRAME_CHECK.md)。
