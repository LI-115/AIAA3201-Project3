# 正式同源70帧：DAV2-S / VDA-S

2026-11-12完成**双模型推理、完整浮点下载、服务器与本地产物审计、固定色标并排视频及AI静态检查**。人工播放复核与最终报告尚待完成，未据此宣称整体稳定性或精度优胜。老师帧数说明的证据是[用户转述](../../assets/video/course_protocol_20261111.json)，正式取min(N,100)，指定70帧全部使用。

## 相同输入与产物验收

两模型直接读取同一批360×640无损RGB PNG，源索引0–69、24FPS，不分别在不同平台解码视频。共享清单SHA `7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300`。两份原始输出均为 `[70,360,640]`、有限float32，输入与协议副本、顺序、NPZ SHA/范围、固定色标及视频全解码帧数/FPS均核验。每方法服务器审计与本地JSON完全一致，**未独立重推理或计算GT精度**。

- [DAV2完整运行证据](../part1b-framewise/formal70_20261112/summary.json)、[服务器审计](../part1b-framewise/formal70_20261112/audit_server.json)、[本地审计](../part1b-framewise/formal70_20261112/audit_local.json)。
- [VDA完整运行证据](../part2b-video/formal70_20261112/summary.json)、[服务器审计](../part2b-video/formal70_20261112/audit_server.json)、[本地审计](../part2b-video/formal70_20261112/audit_local.json)。
- [比较I/O汇总](summary.json)与[控制器完成状态](controller_completed.json)：同步三列视频70帧/24FPS、14张联系表覆盖全部帧。工具的visual_review_completed=false表示生成器没有做视觉验收；另见[AI静态检查范围](static_review.json)，人工播放仍待进行。

DAV2/VDA的NPZ SHA分别为 `91e46698bebadd196ccc2a58082ad7b52a198ede0aca13756357ecd3c1fde1b0` / `3901a74925e36bd52077c51251a57d0ca11a7c1bda338f9828201f58023365d6`。完整NPZ、两份模型视频、共享PNG及三列视频保留本地/服务器忽略目录；三列视频及全部联系表/额外静态图已回传服务器，31文件路径/SHA全部匹配，[传输审计](transfer_audit.json)。三列视频本地位置为 `outputs/course_video_comparison_20261112/rgb_dav2_vda.mp4`，下一位在LOCAL_CONTEXT查询实际机器位置。

## 性能记录及限制

| 方法 | 精度 / 网络输入 | 高层API总耗时 | 每真实帧摊销 | 峰值allocated / reserved |
|---|---|---:|---:|---:|
| DAV2-S | FP32；1×3×518×924 | 5.108188 s | 72.974 ms | 0.403877 / 0.552734 GiB |
| VDA-S | FP16 autocast / FP32参数；4个1×32×3×518×924窗口 | 6.567882 s | 93.827 ms | 7.825791 / 11.699219 GiB |

[原数值CSV](performance.csv)。同一RTX A6000、Torch2.5.1+cu121 / torchvision0.20.1+cu121；原位独立环境分别为Python3.10.22/3.12.16、NumPy1.26.4/2.2.6、OpenCV4.10/4.12，无xFormers。VDA按官方机制补28内部尾帧、执行128次窗口内帧评价，输出只含70真实帧，未增加课程源帧。

每方法预热1次首真实帧（VDA内部为单个32帧窗口），同步计时包括官方API预处理/传输/前向/回原尺寸，VDA还含窗口拼接，DAV2循环含检查/堆叠；排除PNG读取、模型加载、预热及保存。不是纯forward；VDA摊销值不是单帧响应延迟。两次运行均先等待连续三次空闲，再即时检查；但模型加载阶段出现新进程，快照不足以排除计时期间干扰。**不建立独占、等精度或架构速度排名，不为测速重跑。** [DAV2匿名资源](../part1b-framewise/formal70_20261112/gpu_snapshots_anonymized.json)、[VDA匿名资源](../part2b-video/formal70_20261112/gpu_snapshots_anonymized.json)。

## 有限的定性观察

Codex查看全部70帧的14张静态联系表，并放大0/15/20/21/22/30/35/45/69；未播放视频，未代替两位成员审查。各方法使用自身**整段唯一min/max**，较亮表示较近的相对逆深度；颜色跨方法不能解释为同一物理距离。没有逐帧归一化、GT尺度拟合或可用视频深度GT。[色标](normalizations.json)。

1. **正常结构，0/35帧**：两者保留轨道/支架与天空的大轮廓分离，不少细支撑可辨认；这只是外观观察，不是米制几何正确性的证明。[0帧](comparison_000.png)、[35帧](comparison_035.png)。
2. **局部时间外观，20–22帧**：DAV2左侧横轨在固定色标中由粉红更明显地转向橙色；VDA同段变化较缓。[20–24帧联系表](contact_04.png)。这与时间约束抑制局部尺度/外观波动相容，但相机/物体运动未补偿，没有遮挡掩码，不能推出全片或一般意义的稳定性提升。
3. **细节局限候选，15/45帧**：乘客/车厢在深度显示中主要形成合并轮廓，轨道遮挡下的小结构难以分辨；两方法都未提供清晰的精细层次。[45–49帧联系表](contact_09.png)。这限制直接依赖细深度边缘的用途；没有GT，不能把它写成已证实的距离误差或计算失败，需人工确认是否作为报告失败例。
4. **远处显示局限，69帧**：右下树木、旗杆在整段映射中很暗，与天空对比弱；全局色标将该处细差异压缩。[69帧](comparison_069.png)、[65–69帧联系表](contact_13.png)。不能由“看不清”断言原始预测为零或该处深度错误。

静态检查包括官方真实重叠段24–31、46–53、68–69，未计算接缝误差或光流一致性。[frame_descriptors.csv](frame_descriptors.csv)只是每帧原始预测分布，受运动和相对尺度影响，不是质量/稳定性分数。当前结论是有局部变化更缓的例子，**尚不足以证明VDA整体优胜**。

## 复核和接续

实际命令见[统一说明](../../docs/parts/video-comparison.md)和[本次日志](../../worklogs/2026-11-12-formal-video-comparison.md)。两个原环境与源码/权重未移动，冻结NYU/双目和旧smoke未重跑。新模型runner来自7cb6094快照，两个summary中的script SHA与当前文件匹配；比较工具记录自己的SHA。

[比较归档来源](archive_provenance.json)中的文件按字节复制。模型summary只脱敏command中的资产绝对路径，pip本地URL改成原解释器pip list验证的版本pin；源/归档SHA见各模型archive_provenance。比较与审计中的run-summary SHA指原始未脱敏文件，不能与Git脱敏副本直接比较。

下一位先播放完整三列视频，独立复核20–22、45及69帧，确认正常/失败例并署名；不重跑已通过两方法。之后T04只用已有dev795预测做误差诊断，参数/方案冻结前不读取test654选方案。本轮没有开展改进或应用。
