# 2026-11-12 · 正式70帧视频对照

- 执行者 / GitHub账号：Codex辅助，用户LI-115完成终端认证；A/B未绑定。
- AI辅助工具与人工复核：Codex本地终端、SSH直接执行；人工复核待完成。
- 任务ID / 分支 / commit：T03 / feat/vda-preparation / 起点7cb6094；本记录先写已检查事实。
- 工作开始/结束与时区：2026-11-12约00:08起，Asia/Shanghai；DAV2实际01:17、VDA实际02:30；归档检查结束以本轮最终提交时间为准。

## 目标和改动

按用户转述老师规则min(源帧数,100)，正式比较指定过山车全部70真实帧。原70张共享PNG和manifest SHA7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300保留。接手本地分支干净，PR #1仍开放，API返回远端头与本地7cb6094一致；首次git fetch因TLS失败，未擅自改凭据或仓库配置。

## 输入与关键命令

用户已登录，SSH复用实际成功。服务器RTX A6000初查100%利用率、22878MiB占用（49140MiB总量），有470MiB常驻服务和两个新增计算进程；磁盘约4.8GiB可用。用户明确选择“先完成准备，等待GPU空闲”。未启动GPU推理，未改动/终止其他用户进程。服务器实际路径仅见LOCAL_CONTEXT。

用git archive 7cb6094导出独立代码快照，复用原位framewise与VDA解释器/资产，不安装新环境。首次Mac tar携带AppleDouble `._*.png`，严格loader报“Extra or missing shared PNGs”，未放宽校验或运行模型；失败目录保留。随后改用Python USTAR白名单归档（70PNG+3JSON，无xattr/AppleDouble），到独立新输入目录。清单及PNG内容不变，修复仅打包方式。

## 证据与核验

- 服务器两套原位环境对同一70PNG清单、全部文件/像素hash和固定模型资产的CPU预检均PASS，未加载模型或执行推理。预检原JSON已下载至忽略downloads，后续随正式证据归档。
- Python USTAR便携归档73个常规文件（70PNG+3JSON），SHA78cdde56f7e181e7a620af0a074176de420e8e5a8f7df753a7eec2aba2d30265。新增package_shared_video.py重新生成的归档与实际已传输修复归档逐字节hash相同；不靠忽略AppleDouble文件放宽输入校验。
- 新增watch_gpu_idle.py只读资源门禁：无未允许compute PID、util=0、显存<=2048MiB，连续3次15秒采样才输出ready，不是独占预约。用户要求等待GPU空闲，未修改/终止其他用户任务。00:22:33采样时一个20GiB任务已退出，另一个仍活动，未启动模型。
- 新增compare_course_video.py：双方法先审计同一manifest/RGB/浮点，再生成固定整段映射的三列同步视频和覆盖全部帧的联系表，分布描述仅作案例筛选而非质量/稳定性指标。合成临时夹具的比较/错序拒绝、重复可重现USTAR归档和忙碌GPU门禁已通过CPU测试；没有真实模型结果前不声明正式比较成功。

## 准备阶段当时结论（后续完成记录见下文）

先核验两个原环境对同一70张PNG和固定资产的预检，等待新增GPU计算进程退出且利用率稳定空闲，再串行运行两个正式入口、双端审计、并排视频及正常/失败例复核。T02 smoke和冻结NYU/双目不重跑；不编造未执行结果。

## 准备阶段检查

新增便携打包、资源门禁和并排工具已通过合成CPU夹具与编译/diff检查；仓库检查14冻结脚本/46历史JSON不变。GPU等待期间先提交可复核的准备代码和本次直接登录/预检记录；这不是正式模型完成提交。运行与视觉结果只有实际发生后才追加。

服务器两份原始预检JSON现已按字节归档至results/video-inputs/server_preflight_20261112，附各自SHA和代码快照commit；相关Part1-B/Part2-B和统一运行文档已同步成功认证/等待GPU的状态，移除当前描述中失效的认证阻塞。仓库检查194候选文件、265本地链接通过，冻结脚本/证据仍不变。

## 正式DAV2阶段（已执行）

01:17:03.773生成ready，表示连续3次资源采样符合空闲门禁；01:17:06控制器启动DAV2。正式输出70张360×640有限float32，FP32，实际网络输入1×3×518×924，一次首帧预热后同步高层API计时5.108188287820667s，约72.974ms/真实帧，峰值allocated433659904/reserved593494016字节。已将完整NPZ/视频下载至忽略outputs，本地PNG/浮点/视频审计与服务器JSON完全一致。小型证据见results/part1b-framewise/formal70_20261112。

启动时的连续空闲不是预约。DAV2加载阶段的before快照出现一个其他计算进程（260MiB、util=0），after快照又出现新进程；没有连续监控推理计时窗口，故性能仅作共享GPU一次观测，不声称独占或排除干扰，不为测速重跑。VDA前资源重新门禁发现新活动任务，控制器等待，未启动VDA。

summary归档仅将command中的资产绝对路径换成逻辑占位符，pip freeze的本地构建URL换为原环境pip list验证的版本pin；所有源/归档SHA和转换见archive_provenance。审计summary SHA仍指原始未脱敏summary；匿名GPU快照去掉进程标识/名称/路径，仅保留数值及原SHA。独立检查归档hash和除command外所有summary字段一致，PASS。

## 正式VDA、同源比较及本轮结论（已执行）

VDA前继续等待，02:30:43.644生成ready，等待4384.701626s；此前稳定三次采样均只有允许常驻服务、util0、总显存478MiB。控制器02:30:43.776启动VDA，02:31:14前后完成模型产物并通过服务器审计，最终FORMAL_PAIR_OK。实际forward4次 `[1,32,3,518,924]`，FP16 autocast/FP32参数，70输出均有限float32，内部28尾部填充/128窗口内帧评价不增真实源帧。同步高层API6.5678816s、约93.82688ms/真实帧摊销，峰值allocated8402878976/reserved12561940480字节。原始NPZ已下载，服务器/本地审计JSON完全一致，runner SHA与仓库course_video_infer.py匹配。before/after快照已有新进程，利用率0/1%，不声称独占、无干扰或等精度速度排名。

实际推理命令（资产路径脱敏，均在独立服务器快照根执行；两个原位解释器分别运行；完整原command留outputs）：

```bash
"$PROJECT3_DAV2_PYTHON" scripts/course_video_infer.py --method dav2 \
  --frames-root outputs/course_shared_rollercoaster70_portable_20261112 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300 \
  --asset-root "$PROJECT3_DAV2_ASSETS" --input-size 518 --warmup-calls 1 \
  --output outputs/course_dav2_70_20261112
# VDA同参数、method=vda、对应原位解释器/资产，output=outputs/course_vda_70_20261112
```

服务器对两个输出各执行audit_course_video.py；本机下载完整输出后实际执行：

```bash
envs/video/bin/python scripts/audit_course_video.py \
  --output outputs/course_vda_70_20261112 \
  --frames-root outputs/course_shared_rollercoaster70_20261111 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300
# DAV2同样审计，两个方法的本地/服务器JSON分别完全一致。
envs/video/bin/python scripts/compare_course_video.py \
  --dav2-run outputs/course_dav2_70_20261112 --vda-run outputs/course_vda_70_20261112 \
  --frames-root outputs/course_shared_rollercoaster70_20261111 \
  --expected-manifest-sha256 7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300 \
  --output outputs/course_video_comparison_20261112
```

COMPARISON_IO_OK：三列视频70帧/24FPS，14张联系表覆盖全部帧，每方法整段唯一min/max，无逐帧归一化。Codex实际查看14页全部70静态帧及0/15/20/21/22/30/35/45/69完整图，未播放视频。[小型比较证据与详细结论](../results/video-comparison70/README.md)记录正常结构、20–22局部外观变化、15/45细节和69远处显示局限。局部VDA变化较缓，尚未证明整体优胜；无GT、光流或遮挡补偿，不编造稳定性分数。候选细节局限尚未由GT证实为距离错误，人工需确认报告失败例。

T03推理、原始浮点下载、双端产物审计和比较I/O阶段完成，原summary视觉验收false保留，人工播放/案例确认待。控制器成功退出，无待执行GPU任务。下一位先播放完整三列视频并复核上述案例，然后T04仅用已有dev795诊断；T02、正式视频两模型和冻结NYU/双目不重跑，原环境不移动。所有实际路径与完整产物位置已留LOCAL_CONTEXT；摘要路径/pip URL脱敏前后SHA可追溯。没有同时开展改进或应用。

## 最终验证范围与交接

本轮准备代码的check_shared_video_frames.py已通过可重现打包/空闲拒绝/合成比较/错序拒绝等CPU夹具；dbcdff7、b3a6963及95b4920各自GitHub CPU检查已通过。最终新增产物逐文件核验原始/归档SHA，summary除command资产路径外字段完全一致；两方法runner SHA匹配，两个服务器/本地审计分别完全一致，原始summary/NPZ引用、70行描述CSV及全部14页联系表hash通过。只做产物审计，不重复GPU推理或NYU指标。`envs/video/bin/python scripts/verify_repository.py`及`git diff --check`通过，14冻结脚本与46历史JSON保持原hash；新档案未检出机器绝对路径或pip本地file URL。

完整三列比较目录已回传服务器，31文件相对路径及SHA全部匹配，视频SHA1887a5aa761da248bf9c9927949e09fa90a557d62ba988604ee1dec578be0caf；本地与服务器均可交接，检查见results/video-comparison70/transfer_audit.json。02:40左右完成上述归档/传输检查，最终提交/CI时间以GitHub为准。私有仓库及Draft PR #1保留，不合并、不改可见性。人工下一步是播放视频与确认案例，AI下一实验是T04开发集诊断；没有剩余自动GPU等待进程。

最终本地仓库检查：240候选文件、310本地链接，14冻结脚本与46历史JSON hash一致；范围为归档一致性，不替代完整浮点审计。完整浮点的实际双端审计结果另见上述JSON。
