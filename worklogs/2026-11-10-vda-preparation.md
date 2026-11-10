# 2026-11-10 · T02 VDA固定资产与本地最小验证

- 执行者 / GitHub账号：Codex辅助执行；使用用户已授权的LI-115身份，API实查为该账号且仓库权限ADMIN。不追溯分配给两位成员。
- AI辅助工具与人工复核：Codex本地终端、GitHub CLI、官方源码/模型卡查询；人工方法复核尚待进行。
- 任务ID / 分支 / commit：T02本地阶段 / `feat/vda-preparation`；本记录首次写入时尚未提交，最终commit以Git历史为准。
- 工作开始/结束与时区：2026-11-10，Asia/Shanghai；接手精确开始未记录，最终smoke从17:19:42起，结束时间见各summary的UTC字段；本轮收尾时间见最终Git记录。不改历史日志时区。

## 目标和改动

按AGENTS→README→STATUS→AI_HANDOFF→WORKLOG/最新session→Part2-B/Part1-B→协作约定顺序接手。实际起点 `main@9d34940`，工作区干净；`git fetch origin`后只见main，无开放PR、无视频任务占用记录。A/B仍是建议，不绑定人员。私有仓库和授权身份实际可访问，未索取或保存凭据。

选择T02，不同时推进NYU诊断/改进。新增文件责任：`assets/vda/manifest.json`、`requirements-video.txt`、`scripts/{vda_assets.py,setup_video_env.sh,video_inputs.py,vda_smoke.py,audit_vda_smoke.py,check_video_contract.py}`、`results/part2b-video/`。同步相关README、STATUS、AI_HANDOFF、AI提示词、CI与本日志索引。保留所有14个冻结脚本及原始证据；原实验目录、数据、已有环境和预测不迁移、不删除。本阶段结束后不保留独占文件认领。

实现固定官方离线relative Small资产准备、47文件及权重严格hash校验，已有不匹配文件拒绝、不覆盖；新增独立 `envs/video`。输入显式路径及预期源hash，记录真实源RGB/缩放RGBhash、帧序/原FPS；源码未修改，保留官方时间窗口、重叠、keyframe复用、预测间scale/shift与混合。runner仅1/23/32帧，始终smoke，不能标课程完成；失败留状态，新输出目录不得覆盖。共享持久RGB清单与DAV2严格适配仍未实现。

## 输入与关键命令

本机实查为macOS arm64、8GiB内存、无CUDA；原数据/UniDepth权重/NYU dev795及test654完整浮点文件存在，未重新读取全集或调参。机器实际路径及连接信息仍只在忽略的LOCAL_CONTEXT。本轮服务器使用 `BatchMode=yes / ConnectTimeout=10` 只读探测，返回 `Permission denied (publickey,password)`：未登录、未核查GPU占用、未运行GPU实验；不推断其后续可访问性。

固定VDA源码 `4f5ae23172ba60fd7bc11ef671cca678842c7072`，归档SHA `c6b168840ef9c3bea586eb60cda474d01b840843cc68dee58eee36e11ab6c087`。HF revision `256875362cff76724b920335dfb4b29dd611f66e`，Small权重116,440,756字节、SHA `13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609`；已下载并独立文件hash核验，不仅引用API。官方来源见 [Part2-B](../docs/parts/part2b-video/README.md)。项目兼容环境为Python3.12/Torch2.5.1/torchvision0.20.1/NumPy2.2.6，无xFormers/decord/OpenEXR，非上游原requirements逐字复现。

实际执行（仓库根目录）：

```bash
gh repo view LI-115/AIAA3201-Project3 --json nameWithOwner,isPrivate,viewerPermission
git fetch origin
git branch -a
gh api repos/LI-115/AIAA3201-Project3/pulls --jq '.[] | {number,title,head:.head.ref}'
git switch -c feat/vda-preparation
gh api repos/DepthAnything/Video-Depth-Anything/commits/main --jq '{sha, date:.commit.committer.date}'
curl -fLsS 'https://huggingface.co/api/models/depth-anything/Video-Depth-Anything-Small?blobs=true'
PIP_CERT=/etc/ssl/cert.pem bash scripts/setup_video_env.sh
python3 scripts/vda_assets.py --verify-only

envs/video/bin/python scripts/vda_smoke.py \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4 \
  --expected-input-sha256 7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8 \
  --frames 23 --device cpu --fp32 --input-size 98 --max-res 224 \
  --output outputs/vda_smoke_cpu23_20261110_final
# 同样配置 --frames 1，独立输出 outputs/vda_smoke_cpu1_20261110_final

envs/video/bin/python scripts/audit_vda_smoke.py \
  --output outputs/vda_smoke_cpu23_20261110_final \
  --input-video third_party/Video-Depth-Anything/assets/example_videos/davis_rollercoaster.mp4
# 1帧输出同样完成独立审计
envs/video/bin/python scripts/check_video_contract.py
envs/video/bin/python -m pip check
python3 -m compileall -q scripts
bash -n scripts/setup_video_env.sh
git diff --check
```

安装/准备器幂等复核亦实际成功。首次urllib/pip系统Python证书链失败；使用curl正常验证下载，pip改用系统CA，未禁用TLS。第一次手工smoke命令误填源hash，推理前失败，保留 [状态](../results/part2b-video/rejected_input_status.json)，随后使用既有视频核查hash重跑成功。中途一轮23帧也通过，随后补充实际xFormers存在性记录后，用最终代码重跑1/23帧到新目录；未覆盖旧输出。

## 证据与核验

- [结果索引](../results/part2b-video/README.md)、[1帧审计](../results/part2b-video/cpu1/audit.json)、[23帧审计](../results/part2b-video/cpu23/audit.json)。实际FP32、4CPU线程，tensor `[1,32,3,98,168]`；真实输出1/23张float32、全部有限，视频1/23帧、24FPS。23帧实际运行2个32帧窗口、官方追加31个尾部padding，不计入真实帧。
- 审计器独立重开NPZ、完整重解码源及输出MP4，核对全部真实源/缩放RGBhash、索引/顺序、shape/FPS、文件hash与整段色标范围。不是独立重推理或质量/稳定性指标。已查看第11帧PNG；其余PNG已生成归档，未声称逐一视觉审查。
- [archive_provenance](../results/part2b-video/archive_provenance.json)记录运行元数据/环境/预览的来源和按字节复制hash。完整NPZ/MP4及安装日志留忽略outputs/downloads，未入Git。最终1/23帧CPU smoke并行，冷启动时间仅存档，不作速度比较；CPU无GPU显存指标。
- `check_video_contract.py`：严格视频/资产hash、短输入拒绝、RGB通道/帧序/FPS、官方padding/keyframe计数、smoke禁止100帧、归档证据hash均PASS；CI新增此检查，不需Torch/下载。
- 另在临时副本追加注释、插入额外Python文件，`verify_source`均拒绝；实际固定源未修改。symlink/错误字节数/错误hash拒绝由CPU契约检查覆盖。
- `check_stereo_protocol.py` / `check_nyu_protocol.py`：使用原本地CPU解释器只读执行，均PASS；`check_framewise_io.py`使用新video环境PASS。未更改原环境依赖、未重新跑15场景/dev795/test654。
- Python编译、`bash -n`、`pip check`、`git diff --check`均通过。仓库冻结hash/链接/入库范围及GitHub CI结果在本日志末尾收尾记录中补充。

## 结论、限制与下一步

完成并验收T02本地阶段；**T02整体未完成**，尚缺实际Linux环境、CUDA FP16 / 默认518的单帧与23帧验证。无xFormers fallback的默认分辨率显存行为未实测。服务器旧环境记录为Python3.10，新profile需要另备Python3.12解释器，不能原地升级旧环境。GPU登录及共享资源协调仍是前提。

下一位先读Part2-B的服务器验收命令：实际登录/协调GPU → 在独立checkout创建视频环境 → 跑1/23帧CUDA smoke → 独立审计并归档环境/tensor/状态。若GPU仍不可用，不重复本轮CPU验证来冒充GPU验收；可以另接T04只用已有dev795诊断。

T01的70/100素材问题未改变。素材/许可锁定后另建正式入口，给DAV2新增强制hash适配，并让两模型消费同一持久真实100帧清单；保留冻结DAV2。NYU改进、应用、报告未在本轮开展，A/B建议分工未绑定人员。人工尚需复核方法与证据，本轮AI检查不代替两位成员理解实验。

## 收尾记录

- 本地 `python3 scripts/verify_repository.py`：PASS，149候选文件、188本地链接、14冻结脚本和46历史证据hash一致；精简Stereo/NYU表格一致。此检查未重读NYU完整数据/预测。
- 新CPU契约及归档核验PASS；最终1/23帧summary中的runner、解码器、资产工具和requirements的hash均与当前文件匹配。
- `PIP_CERT=/etc/ssl/cert.pem bash scripts/setup_video_env.sh` 幂等执行PASS，pip无依赖冲突；未写入系统或原环境。
- 实现commit `ec6e126a0a0af2343ee55ede1e508e7152690e6f` 已推送 `origin/feat/vda-preparation`，[草稿PR #1](https://github.com/LI-115/AIAA3201-Project3/pull/1)已建立，未合并；仓库保持私有。此次收尾证据作为后续真实文档提交，不回写该commit。
- [push CI](https://github.com/LI-115/AIAA3201-Project3/actions/runs/42791014327)与[PR CI](https://github.com/LI-115/AIAA3201-Project3/actions/runs/42791075740)均SUCCESS。PR CI于2026-11-10 17:29:23（Asia/Shanghai）完成：Ubuntu/Python3.12安装requirements-checks后，stereo/NYU/framewise/video契约和仓库核验逐项成功。该Linux CI没有安装VDA模型环境、没有下载权重或运行GPU。
- 推送后实查分支与远端同步、工作区干净；Git不追踪data/checkpoints/third_party/envs/outputs/downloads/logs或LOCAL_CONTEXT。用户授权身份仍为LI-115；未对队友发送消息、未绑定A/B，草稿等待人工复核。
- 本次收尾记录于17:30左右（Asia/Shanghai），对应精确提交时间以Git记录为准。
