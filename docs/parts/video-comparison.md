# DAV2 / VDA 正式共享输入入口

2026-11-11用户转述老师解释：**超过100帧取前100，不足100取全部**。因此原指定过山车正式使用全部70真实源帧，不需要换视频或补帧。[来源及规则](../../assets/video/course_protocol_20261111.json)标明这是用户转述，未独立查看教师原文。原70帧完整性核查依然有效，旧“必须100帧”的阻塞解释已被本次澄清取代。

## 本轮已完成的范围

完整扫描源MP4至EOF，核对源SHA/字节数及70帧后，一次性输出70张360×640 RGB无损PNG；原始960×540 RGB和缩放RGB均记录字节hash。两模型的新入口读取同一份PNG，不再分别解码MP4，因此可严格检查跨平台传输后的输入是否相同。

已实际重新读回70张PNG并核对文件/像素hash；DAV2/VDA源码、权重和共享输入预检均PASS。完整输入在忽略的 `outputs/course_shared_rollercoaster70_20261111`，清单SHA为 `7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300`；[小型证据](../../results/video-inputs/README.md)。**两模型正式70帧及双端审计已通过，并排/AI静态检查完成**：按用户要求分别等到稳定空闲后运行，用户主观视频反馈已于2026-11-15记录，报告整理待，见[正式比较](../../results/video-comparison70/README.md)。

冻结 `framewise_baseline.py`、`run_stage1b_server.sh` 与 `vda_smoke.py` 保留。旧入口的 `--pilot-70` / `course_clip=false` 是历史语义，不用于本次正式运行，不把旧smoke事后改名当完成。

## 已实际执行的准备与预检

```bash
envs/video/bin/python scripts/shared_video_frames.py \
  --video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --expected-video-sha256 7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8 \
  --output outputs/course_shared_rollercoaster70_20261111

envs/video/bin/python scripts/shared_video_frames.py \
  --verify outputs/course_shared_rollercoaster70_20261111 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300

envs/video/bin/python scripts/course_video_infer.py --method dav2 \
  --frames-root outputs/course_shared_rollercoaster70_20261111 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300 \
  --validate-only
# 同参数 --method vda：资产及输入预检PASS，不导入Torch/不执行推理
envs/video/bin/python scripts/check_shared_video_frames.py
```

已有不匹配资产拒绝、不覆盖。DAV2新入口严格使用原固定commit/权重SHA，VDA使用已验证官方offline Small。CPU检查覆盖真实短片、70/100/101帧、选取min(N,100)、源hash/EOF计数、缺帧/多帧/改像素/重复源编号拒绝、固定色标视频及NaN预测拒绝；合成预测只存在临时测试目录，不是模型结果。

## GPU运行与审计：两模型已执行

本轮实际建立SSH认证，核查共享GPU/进程并按用户要求分别等待空闲后运行。后续会话仍需重新核查访问和资源状态。保留所有原环境位置，使用已有解释器；可用 `--asset-root` 指向已有已核验资产目录，不复制或搬动venv。机器实际位置见忽略的LOCAL_CONTEXT。

将代码及**完整70张PNG、frame_manifest.json、course_protocol.json、status.json**传至独立工作目录。不得只传Git中的小清单，然后在另一平台重新解码来冒充相同RGB；可传原始已生成PNG目录，传完再次执行 `--verify`。以下变量填入实际解释器/资产根目录，不写入Git：

```bash
export PROJECT3_DAV2_PYTHON=/absolute/path/to/existing/framewise/bin/python
export PROJECT3_VDA_PYTHON=/absolute/path/to/existing/video/bin/python
export PROJECT3_DAV2_ASSETS=/absolute/path/to/existing/dav2/project
export PROJECT3_VDA_ASSETS=/absolute/path/to/existing/vda/project
export PROJECT3_SHARED_INPUT=outputs/course_shared_rollercoaster70_portable_20261112
export PROJECT3_SHARED_SHA=7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300

# 两个方法先分别validate-only，再协调后串行运行；必须使用新输出目录
"$PROJECT3_DAV2_PYTHON" scripts/course_video_infer.py --method dav2 \
  --frames-root "$PROJECT3_SHARED_INPUT" --expected-manifest-sha256 "$PROJECT3_SHARED_SHA" \
  --asset-root "$PROJECT3_DAV2_ASSETS" --output outputs/course_dav2_70_20261112
"$PROJECT3_VDA_PYTHON" scripts/course_video_infer.py --method vda \
  --frames-root "$PROJECT3_SHARED_INPUT" --expected-manifest-sha256 "$PROJECT3_SHARED_SHA" \
  --asset-root "$PROJECT3_VDA_ASSETS" --output outputs/course_vda_70_20261112

"$PROJECT3_VDA_PYTHON" scripts/audit_course_video.py \
  --output outputs/course_vda_70_20261112 --frames-root "$PROJECT3_SHARED_INPUT" \
  --expected-manifest-sha256 "$PROJECT3_SHARED_SHA"
# DAV2输出同样审计；可用同一CPU解释器检查两个方法，不需要GPU。
```

## 输出与结论边界

每个新运行保存输入/协议副本、源与模型hash、原始float32 NPZ、固定全段色标视频、少量预览、summary/status、实际网络输入和精度、pip freeze及GPU前后快照。状态分别记录“推理完成”“帧数规则满足”“视觉验收尚未完成”，不由输入准备或单模型成功直接宣布整个视频实验完成。

默认input_size518，DAV2保持FP32，VDA保持官方FP16 autocast/FP32参数；每方法默认一次预热，DAV2为首帧，VDA为首真实帧通过官方32帧填充窗口。VDA对70源帧按原机制运行4个窗口、内部末帧填充28个，返回70张；内部128次模型帧计算不计额外源帧。

同步计时排除PNG读取、模型加载、预热与输出，包含高层官方推理的预处理/传输/网络/回原尺寸；DAV2循环还含逐帧检查/堆叠，VDA还含窗口拼接。不是纯网络forward计时；FP32/FP16及并发差异必须披露，VDA摊销耗时不是逐帧独立延迟。峰值allocated/reserved是本进程分配器值，不是整卡独占占用。

原视频没有米制深度GT，不计算虚构RMSE；整段各自固定映射与极性，不逐帧归一化。双方法同源审计、完整浮点下载、同步并排视频及AI静态检查均完成，具体局部变化和细节/显示局限已记录；人工播放及报告失败例确认待，未建立整体稳定性结论。


## 2026-11-12服务器准备与便携传输

本次已实际复用用户认证、传输代码与70PNG，并在原framewise和VDA两套解释器中通过全部输入/资产CPU预检。GPU发现其他计算进程满载，用户选择先准备并等待空闲；没有在繁忙GPU上抢跑。当前进展见 [本次日志](../../worklogs/2026-11-12-formal-video-comparison.md)。

Mac原生tar可能自动加入 `._*.png` AppleDouble和xattr，严格loader会把它们视为多余帧并拒绝。已新增可重现USTAR白名单打包工具，不放宽输入检查：

```bash
envs/video/bin/python scripts/package_shared_video.py \
  --frames-root outputs/course_shared_rollercoaster70_20261111 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300 \
  --prefix course_shared_rollercoaster70_portable_20261112 \
  --output downloads/shared70_portable.tar
```

该归档只含70PNG+3JSON，清单和像素不变；无xattr/AppleDouble/机器owner，实际重生成的归档SHA与已验证传输包一致。传输后按新前缀设置frames-root并再验证，不能自行忽略额外PNG或重解码视频。

`watch_gpu_idle.py`只读监测NVIDIA：先人工辨认原常驻服务PID，允许名单之外的compute PID必须全部退出、util=0且显存低于阈值，连续3次15秒采样才输出ready。不会终止任务、占位或保证独占；新进程即使暂时util=0也不会被当作空闲。正式运行前仍检查即时状态。

运行及审计完成后，`compare_course_video.py`先验证两个方法同一清单/RGB与原始浮点，再生成RGB/DAV2/VDA三列固定色标视频、0/中间/末帧PNG和覆盖全部源帧的联系表。分布CSV只是描述，不是无GT的质量/稳定性分数：

```bash
envs/video/bin/python scripts/compare_course_video.py \
  --dav2-run outputs/course_dav2_70_20261112 \
  --vda-run outputs/course_vda_70_20261112 \
  --frames-root outputs/course_shared_rollercoaster70_20261111 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300 \
  --output outputs/course_video_comparison_20261112
```

此处对照命令已在取得两份正式输出并通过双端审计后实际执行。模型输出完整性、视频可解码与人工视觉结论分别记录；不从静态分布变化直接推断闪烁，也不声称重新运行了模型来“独立复现”。


## 2026-11-12完成的推理与产物验收

DAV2在01:17、VDA在02:30（Asia/Shanghai）分别通过资源门禁后启动；两个新目录输出均通过服务器与本地完整PNG/浮点/视频审计，控制器已成功退出，无待启动任务。两份NPZ已下载，不独立重新推理。[比较汇总与观察范围](../../results/video-comparison70/README.md)、[本轮完整日志](../../worklogs/2026-11-12-formal-video-comparison.md)。

两模型均使用input_size518、warmup_calls1。DAV2 FP32、耗时5.108188s、峰值allocated0.403877GiB；VDA FP16 autocast/FP32参数、4窗口、耗时6.567882s、峰值allocated7.825791GiB。加载阶段新进程出现，前后快照不足以排除计时期间干扰；不做等精度、独占或架构排名。全部14张静态联系表及9张完整图已检查，人工视频播放尚未进行。下一步是人工复核与dev795诊断，不重跑模型。

## 2026-11-15人工主观反馈更新

用户已反馈中间DAV2闪烁较右侧VDA频繁，尤其物体重叠处；VDA变化更平稳，远处树木可辨但不够清楚。[原话与证据范围](../../results/video-comparison70/human_review_20261115.json)。用户未指定精确帧号或播放覆盖范围，不能推定为对先前20–22/45/69帧逐一确认。该新记录独立于11月12日原始summary及AI静态检查；不重跑模型、不改指标。下一步整理报告并接续仅dev795的T04诊断。
