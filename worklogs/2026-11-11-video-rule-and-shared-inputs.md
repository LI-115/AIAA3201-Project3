# 2026-11-11 · 老师帧数澄清与正式共享70帧准备

- 执行者 / GitHub账号：用户提供老师解释；Codex实施与核验，使用已授权LI-115身份访问GitHub。A/B仍是建议，不绑定成员。
- AI辅助工具与人工复核：Codex本地终端及GitHub CLI；教师原文未独立查看，人工方法复核待完成。
- 任务ID / 分支 / commit：T01帧数口径、T03输入/入口准备 / feat/vda-preparation；起点f438a79，本记录首次写入时尚未提交。
- 工作开始/结束与时区：2026-11-11，Asia/Shanghai；精确开始未记录，结束以Git记录为准。

## 目标和改动

用户转述：“问了老师，那个要求的意思是超过100帧用100，不够就用原本的”。按当前用户指令更新为前min(真实源帧数,100)，指定过山车正式使用全部70帧。来源写入 [course_protocol_20261111.json](../assets/video/course_protocol_20261111.json)，类型为user_report_of_teacher_clarification；没有伪称直接看到教师消息/截图/Canvas更新，老师沟通的实际日期未提供。

开工读取AGENTS、README、STATUS、AI_HANDOFF、WORKLOG、最新CUDA session、Part1-B/2-B、协作约定，检查工作区干净并fetch远端；原分支/草稿PR #1仍在，无其他视频任务占用记录。用户新指令覆盖AGENTS旧“必须100帧”的约束；已更新当前规则，但保留旧日志、smoke/pilot状态及冻结代码，不追溯改标完成。

本轮文件责任：新增 `shared_video_frames.py`、`course_video_infer.py`、`audit_course_video.py`、`check_shared_video_frames.py`；规则资产、共享输入小型证据、统一运行说明及当前README/状态/提示词/交接同步。没有改动原14冻结脚本、现有VDA smoke或历史46份JSON证据。原工作目录/环境/完整预测不迁移、不删除。任务结束后不保留文件独占认领。

## 输入与关键命令

指定MP4 SHA为7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8，1,809,560字节。完整扫描至EOF为70帧，24FPS、540×960；按max_res640统一缩放至360×640，在Mac上一次解码生成70张无损PNG。每张记录原源RGB、准备后RGB及PNG文件hash，源索引0–69，帧率不变、无抽样/插值/拼接；服务器不得再解码MP4替代这批输入。

复用本地独立envs/video（Python3.12 / Torch2.5.1）。仅补齐本机固定DAV2资产：原upstream_source.py从已固定SHA归档准备74文件；官方Small权重99,218,434字节，SHA715fade13be8f229f8a70cc02066f656f2423a59effd0579197bbf57860e1378，严格验证后落忽略目录。VDA继续复用已核验资产，不重跑模型。

实际执行（仓库根目录）：

```bash
python3 scripts/upstream_source.py --root .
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
# 同样参数 --method vda，均为CPU文件/输入预检，不构造模型、不执行推理。
envs/video/bin/python scripts/check_shared_video_frames.py
envs/video/bin/python scripts/check_video_contract.py
python3 -m compileall -q scripts
python3 scripts/verify_repository.py
git diff --check
```

本轮尝试原SSH ControlPath + BatchMode，返回Permission denied(publickey,password)。没有当前服务器会话，没有取得新的GPU占用，也没有传输这批70PNG或执行新GPU入口。不把昨天的GPU协调/运行当成本次正式测量；不索取或保存密码/令牌。具体连接/环境位置仅见忽略LOCAL_CONTEXT。

## 证据与核验

- [共享70帧证据](../results/video-inputs/README.md)：frame_manifest、input_status与preparation均标输入准备/CPU预检，inference_executed=false、gpu_entry_exercised=false。清单SHA为7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300。70张PNG已重新读回并验证文件/像素hash；完整PNG仍在忽略outputs，未入Git。
- DAV2/VDA两模型固定源码/权重及同一共享输入预检PASS；只核对文件和输入，不声称新GPU代码路径已运行。新GPU入口保留DAV2 FP32、VDA FP16及官方时序机制，70帧VDA预期4窗口、内部填充28，返回70张。该预期来自已固定官方算法，尚无本次实际GPU观测。
- `check_shared_video_frames.py` PASS：1/23/70/100/101等选择规则；合成真实编码短片、70/100/101完整扫描及min(N,100)选择；RGB顺序、缺失/多余/篡改PNG、错误源/清单hash、重复源编号、错误总帧数/输出覆盖拒绝；固定全段色标视频与NaN预测拒绝。模型预测夹具仅在临时测试目录生成，标SYNTHETIC TEST，不是模型实验结果。
- 实际70帧小清单/hash/状态与两模型资产预检已加入CPU CI的静态证据核验，不下载模型或PNG，不执行GPU。旧video契约、Python编译、diff检查均PASS。仓库冻结14脚本/46历史JSON hash仍一致。
- 新模型运行与审计保存输入/协议副本、原始浮点、视频、固定映射和环境/计时；区分帧数满足、推理完成与视觉验收，不由prepare/preflight直接宣布T03完成。**这些运行和正式审计尚未发生**。

## 结论、限制与下一步

本阶段完成：旧100/70素材数量阻塞解除，规则与交接记录更新，正式70张共享PNG和两模型严格入口准备/CPU预检通过。T01的Canvas版本/截止仍未知；T03正式GPU推理、双端原始预测审计、并排视频/具体正常与失败帧分析仍未完成。

下一位先恢复安全SSH认证并核查/协调GPU；传输最新代码及完整PNG目录到独立工作目录，保留所有旧解释器原位，通过asset-root复用各自资产。传输后按 [统一运行说明](../docs/parts/video-comparison.md) 验证同一manifest/全部PNG，再串行执行新DAV2/VDA正式70帧、审计及人工比较。不要重跑T02来替代T03，不重新解码替换已选PNG，不改名历史smoke/pilot，不捏造性能/稳定性结论。

本轮没有训练、NYU诊断/改进或应用，没有重算已完成15场景/dev795/test654。后续提交/远端CI在收尾时补记。

## 收尾核验

- 本地stereo/NYU/framewise/video/shared-video共五项CPU检查均PASS；编译与diff检查PASS。仅协议/夹具/轻量证据检查，不重跑模型或NYU全量评价。
- 仓库核验187候选文件、261本地链接、14冻结脚本及46历史JSON hash一致。完整PNG、模型权重、源码和环境仍在忽略目录，LOCAL_CONTEXT未入库。
- 代码与证据将沿用草稿PR #1更新；远端提交/CI在实际成功后补记，不合并或改变仓库可见性。

## 远端发布与验收

- 实现commit `45a7dc20803bd83071cb64358df52a1dd4e0dde8` 已推送至feat/vda-preparation；[草稿PR #1](https://github.com/LI-115/AIAA3201-Project3/pull/1)标题/说明已更新为老师澄清规则与共享70帧准备，未合并。仓库仍为私有。
- 该实现的 [push CI](https://github.com/LI-115/AIAA3201-Project3/actions/runs/43024728354) 和 [PR CI](https://github.com/LI-115/AIAA3201-Project3/actions/runs/43024736750)均SUCCESS；包含新共享帧CPU契约，不运行GPU模型。
- 发布后本地/远端一致且工作区干净；最后实查本地SSH认证socket已不存在。源70帧数量条件已满足，剩余是实际认证/资源协调及正式GPU执行和分析，不再等待新的长视频或替代许可。
- 本次发布记录作为后续真实文档提交，不回写实现commit。
