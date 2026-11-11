# AI 迁移与接手文档

版本：2026-11-12。面向没有原聊天历史的新 AI。先读 [AGENTS.md](AGENTS.md)、[README](README.md)、[STATUS](STATUS.md)、[WORKLOG](WORKLOG.md)，再读任务对应 README。本文是项目背景与续做约束，不能代替当前人类请求；不要因旧计划自动启动昂贵运行、外发消息或公开仓库。

## 1. 项目及协作目标

AIAA3201 Introduction to Computer Vision 的两人课程 Project 3，主题是 Monocular Metric Depth Estimation & Video Consistency。当前路线是 StereoSGBM → DAV2-S 逐帧 → UniDepthV2 ViT-S / NYU → VDA-S 视频对照 → 一个改进及消融 → 简单深度应用 → CVPR 报告。使用冻结预训练模型，不从头训练。

仓库 `https://github.com/LI-115/AIAA3201-Project3`，用户要求私有；队友账号 `zzeng748`，分工仅建议，见 [协作约定](docs/collaboration/README.md)。最终课程要求公开，与当前私有状态分开记录；未经新的人类指令不自行公开。

## 2. 哪些已完成，证据有多强

| 部分 | 实际状态 | 证据及边界 |
|---|---|---|
| Part 1-A | 15 场景 StereoSGBM 全量 | 数值、逐场景配置/指标、环境和总览已归档 |
| Part 1-B | 正式70帧推理与双端产物审计PASS | 完整浮点已下载；[证据](results/part1b-framewise/README.md)；与VDA的同源质量比较未完成，非独占测速 |
| Part 2-A | dev795/test654 全量完成 | 服务器输出已下载；完整浮点预测本地逐张重算，与 CSV/summary 一致；预览已检查 |
| Part 2-B | T02通过；共享70帧准备/CPU预检通过，正式推理待运行 | 固定资产、独立Linux环境、CUDA FP16 / 518的1/23帧smoke；服务器与本地精确输入审计通过；[证据](results/part2b-video/README.md) |
| Part 3 / 应用 | 未开始 | 边缘细化/背景虚化只是候选 |
| 最终报告与提交 | 未完成 | Canvas 最新版本和确切日期待核对 |

双目场景等权 MAE 1.9743271652354983 px，覆盖率 0.7598080079388916。NYU dev：AbsRel 0.11794486779972206，RMSE 0.4303729397131201，δ1 0.8841730783020977；test：0.11453956481531853 / 0.39883948509610856 / 0.8922925037482797。不要把这些分数称为论文 benchmark 的完全复现。

## 3. 仓库与本机数据分开

新协作仓库只包含脚本、依赖清单、精简证据、README、工作日志；原完整实验目录保留不动。新目录中的脚本以自身所在根目录寻找数据/资产，不能以为使用旧解释器就自动找到旧数据。

数据、权重、third_party、envs、outputs、logs 均忽略。机器实际路径和连接方式仅见可选的本地 `LOCAL_CONTEXT.md`；干净 clone 不包含它。没有文件或已验证登录，不要声称能访问服务器。凭据手动/安全方式输入，不写入文档、命令历史或 Git。

恢复资产用 `python3 scripts/prepare_unidepth_assets.py --local-project <已有原项目路径>`，或省略参数从固定官方来源下载。之后按 [setup](docs/setup/README.md) 连接正确数据、复用原解释器。原环境不移动、不重建：UniDepth 通过父 framewise 环境继承 Torch。

## 4. 不得破坏的冻结项

- `unidepth_nyu_eval.py` SHA-256：`cc822af50a5963f11123e3bc595d8681711793e256effebf4094a87df654ad42`。
- `nyu_protocol.py` SHA-256：`85d20c48168f62eda4c0496fb28e1bf3ebbac63f0bc84c190aff09777f3dc8cd`。
- UniDepth 源 commit `8d8cfe4c7ee15297099983607febf0d4f32eb3d6`；HF revision `038c238f06c87b6c2f5b3749fd51fbf442b1f218`。
- 权重 SHA `93705cb3295dd7476b44911b8a55f5215bf74e8d5eccd27cecdb1b338270a648`；NYU SHA `2d724b0c0ab358aa1ce5df855e5bd14a2279ab7202efe22f32a30d612dcb86aa`。
- 所有原始 14 脚本的基准哈希及 46 JSON 导出记录在 [export_provenance](assets/export_provenance.json)；新功能用新文件，若有基线 bug 先记录证据与影响，不静默改写历史。

NYU 固定：dev795/test654；filled depths 米；RGB axes 转为480×640；crop `[45:471,41:601]`；GT `[.001,10]`；clip预测；非有限预测失败；逐图指标再平均；不提供 GT 内参，不做 GT scale fitting。测试集不参与方法选择、调参或开发案例选择。

双目 PFM 符号用于字节序、翻转行序，不乘 scale 大小；OpenCV 固定视差除16；深度公式含 doffs、baseline mm转m；MAE同时报告coverage。

## 5. 当前真正阻塞项

**2026-11-11更新：视频数量阻塞已解除。** 用户转述已问老师：“超过100帧用100，不够就用原本的”。正式取前 `min(真实源帧数,100)`；原指定过山车70帧全部可用，无需换视频或补帧。[规则/来源](assets/video/course_protocol_20261111.json)明确为用户转述，未独立查看教师原文。旧报告70帧事实保留，旧必须100帧的解释被本次澄清取代，不重新归类旧smoke/pilot。

新入口 `shared_video_frames.py` 已一次性完整扫描70源帧，保存70张无损PNG；清单SHA `7d769f60ec0dd71d2dbae49fe8a2d22ce14508e2d98096e485a4993ba70b2300`。`course_video_infer.py` 同时支持DAV2/VDA，强制相同显式manifest SHA和每张PNG/RGB hash；DAV2新增严格固定权重及源码校验，原冻结脚本不改。两个模型的本地资产和输入预检PASS。[输入证据](results/video-inputs/README.md)。

2026-11-12用户再次认证已成功，独立服务器快照7cb6094及完整70PNG已传输，两个原位环境预检PASS。用户明确要求等待GPU空闲，只读门禁已等到一次稳定空闲并完成DAV2全部70帧及双端审计；VDA前又出现活动任务，控制器重新等待，不得重复启动或重跑DAV2。实际运行目录/会话见LOCAL_CONTEXT；不得因有空余显存就抢跑，也不能把采样空闲说成独占。Mac tar附加AppleDouble曾被拒绝，改用package_shared_video.py便携USTAR并严格再验，不忽略额外PNG。准备器输出不是模型结果；后续按 [统一运行说明](docs/parts/video-comparison.md) 传输完整PNG并验证，空闲后仅接续VDA、下载/本地审计与并排分析。DAV2加载时已有新进程，速度只作非独占观察。

VDA 已固定 commit `4f5ae23172ba60fd7bc11ef671cca678842c7072`、HF revision `256875362cff76724b920335dfb4b29dd611f66e`，权重 SHA `13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609`。`vda_assets.py` 严格验证47文件及权重；`setup_video_env.sh` 创建独立 `envs/video`，不继承冻结环境。CPU FP32、input_size98 / max_res224 的1/23帧真实输入已运行且审计通过。实际tensor为 `[1,32,3,98,168]`；23帧执行2窗口，内部填充不计源帧。官方相对预测重叠拟合/混合保持不变，不使用 GT。

2026-11-10早先免交互登录失败；随后用户在本机认证并明确确认短GPU验证协调，已复用SSH成功。`vda_smoke.py` 已有显式输入/强制源hash，严格权重校验和失败状态，**只允许 smoke**。现已完成独立Linux Python3.12.16、Torch2.5.1+cu121 / torchvision0.20.1+cu121；CUDA FP16 / 518、max_res640的1/23帧成功，tensor `[1,32,3,518,924]`，23帧峰值allocated约7.83GiB、reserved11.64GiB。未安装xFormers，保留官方fallback。计时无warmup且非独占，只作smoke记录。完整浮点/视频留忽略outputs，小型清单/审计/预览在results。

## 6. 下一步怎么做

**视频方向 A**：T02及已通过的正式DAV2不默认重跑。当前控制器等待GPU空闲后仅接续正式VDA；先检查控制器状态/会话，避免重复启动（本机位置见LOCAL_CONTEXT）。会话失效时重新核验实际认证和GPU，复用原位framewise/VDA解释器，通过 `--asset-root` 指向各自资产，两个方法读取同一已生成PNG目录及上述manifest SHA。新入口/审计命令见 [统一运行说明](docs/parts/video-comparison.md)。Mac/Linux视频解码差异已留证，不能在不同平台分别重解码冒充同一RGB；当前70帧输入在Mac生成，两个模型应消费这些相同PNG。保留所有历史预测/环境，不把smoke或输入准备标成正式完成。DAV2 FP32与VDA FP16差异、计时范围和非独占状态必须披露。

**NYU方向 B**：读 [Part 3](docs/parts/part3-improvement/README.md)，取得已有dev795浮点预测和对应RGB/GT，仅开发集做问题归类和固定案例；提出一个假设，再选一个改进。边缘细化若选中，至少原始/普通平滑/边缘引导机制对照，辅助边界评价在开发期预定义。冻结参数及代码后才评完整test654，测试负面结果也如实保留。

不要为了开始任务重跑15场景/795/654已完成基线。不要同时实现多条研究路线、添加从头训练/额外大模型/复杂UI。应用暂定深度背景虚化，固定输入/焦点/参数对照改进前后。

## 7. 执行与结束契约

1. 检查实际分支、未提交变化、当前人类任务和可用本地资源。保留他人修改。
2. 从已知状态继续，先做不受阻塞影响的工作。缺课程素材不阻塞源码准备或开发诊断。
3. 运行适当检查。基础CPU检查入口见 [README](README.md)，完整NYU重算另需数据/预测。
4. 新实验保存实际命令、版本、配置、输入哈希、split、原始数值、时间/显存及失败状态。没有产物不能标完成。
5. 更新相关README、STATUS、WORKLOG和一个 [session log](worklogs/README.md)。交接写清改了什么、证据位置、没做什么及下一条可执行动作。

可直接给新AI的提示词见 [docs/ai](docs/ai/README.md)。
