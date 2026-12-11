# AI 迁移与接手文档

2026-12-11 使用[首页跨栏架构图版报告和 Canvas ZIP](worklogs/2026-12-11-final-report-wide-workflow.md)。报告 PDF 与源稿通过公开提交分支提供，最终 Canvas ZIP 保留本机。

2026-12-11 最终 Canvas 只上传一个 ZIP，外层包含报告 PDF 与 Project 3 必交的 `depth_results.zip`。使用本地 `outputs/submission/AIAA3201_Project3_Final_Submission.zip`，详见[打包记录](worklogs/2026-12-11-canvas-final-submission-zip.md)。提交分支已同步并公开，摘要链接已在未登录浏览器验证。Canvas 上传待办。

2026-12-11 提交版入口为 `submission/project3-final` 的 [报告说明](reports/final/README.md)。按[本轮记录](worklogs/2026-12-11-final-report-submission-review.md)核对已编译报告、冻结测试和本地演示包。公开可见性和 Canvas 仍待。

2026-12-11 [H+ 正无穷映射到 10 m 的补充评估](results/part3-improvement/depthpro2h_posinf10_20261211/README.md)可从已有原始预测复现，不需模型推理。原协议和补充分析分别归档。

2026-12-11 [Depth Pro 2 H+ 外部对照](results/part3-improvement/depthpro2h_test654_20261211/README.md)完整导出，原始预测在个人 scratch，路径见本机上下文。5 张出现非有限预测，既定评价显式失败。接续先查看异常审计和已归档区间，保留两组 MoGe-3 原样。

2026-12-11 [深度结果提交包](worklogs/2026-12-11-depth-results-submission-package.md)已生成并完成解压验收。本地从 `outputs/submission/depth_results.zip` 取包，提交时比对记录中的 SHA-256。Canvas 仍待提交。

2026-12-11 [冻结校准效率](results/part3-improvement/moge3_calibration_efficiency_20261211/README.md)已实测并进入最终报告。保留 120 对计时。下一阶段整理演示包和提交材料。

2026-12-10 [MoGe-3 同焦点虚化对照](results/application/moge3_calibration_blur_20261210/README.md)已进入最终报告。原图、两版渲染和哈希在本地输出。接续可直接打包演示素材。

2026-12-10 [最终报告](reports/final/README.md)已引用冻结单倍率最终 test654 表。旧虚化图明确对应 UniDepthV2。接续查看报告的 Remaining checks，优先用已保存的 MoGe-3 拟合集深度做同焦点演示。

2026-12-10 最新接续见 [MoGe-3 单倍率最终 test654](results/part3-improvement/moge3_single_scale_test654_20261210/README.md)。完整测试浮点已经下载及核验。下一阶段在最终报告引用新表和一次性冻结证据，原始基线与历史实验仍分别有出处。

2026-12-10 接手看 [172 张确认结果与冻结参数](results/part3-improvement/moge3_calibration_confirm172_20261210/README.md)。单倍率在全图和带外点估计领先，两参数边界带点估计领先，配对区间跨零。保留冻结参数及固定一步基线。test654 未运行。

2026-12-10 接续见 [固定一步五折校准结果](results/part3-improvement/moge3_fit623_calibration_20261210/README.md)。原始 623 张 FP32 深度已保存并核验；两参数通过拟合集筛选，五折系数只用于折外评价。若启动新阶段，需按当时用户指令决定是否固定最终参数并使用独立确认集。

2026-12-10 接续见 [单调米制校准执行说明](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#单调米制校准的拟合集实验)。先检查共享 GPU，再在个人 scratch 导出 623 张固定一步 FP32 深度，完成后执行分场景五折比较。原始、单倍率、两参数三组，保持确认集与测试集留出。

2026-12-10 接续见 [固定一步的剩余误差诊断与校准设计](results/part3-improvement/moge3_fixed1_residuals_20261210/README.md)。全量 623 只有逐图指标，深度区间带符号分析只覆盖 20。若实施，先导出拟合图一步浮点预测，再做分场景标定对照。确认集及测试集仍留出。

2026-12-10 [同图模型对照](results/part3-improvement/nyu_fit623_model_comparison_20261210/README.md)已完成。MoGe-3 固定一步在这批图优于 MoGe-2 和冻结 UniDepthV2。完整 MoGe-2 浮点预测见本机上下文，紧凑逐图证据已归档。接续从固定一步的剩余误差及拟合集分析开始。

2026-12-10 固定一步为选定基线。[三步受益图分析](results/part3-improvement/moge3_fit623_characteristics_20261210/README.md)收录分场景交叉验证与同预算对照，仅用 623 张拟合图。RGB 是可复核的候选线索，未满足替换固定一步的条件。

2026-12-10 见 [拟合集完整结果](results/part3-improvement/moge3_fit623_20261210/README.md)。第一步变化分数未通过候选筛选，当前固定一步作为效率对照。此候选结束于拟合集，172 张确认集与 test654 仍留出。

2026-12-10 接续见 [拟合集执行入口](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#623-张拟合集执行入口)。专用脚本已传到 scratch 子目录。等课程 A6000 释放显存后，用同一配置运行固定一步及三步，取回 623 条记录再分析。路径见本机上下文。

2026-12-10 接续从 [MoGe-3 波动跟踪及 20 图实测](results/part3-improvement/moge3_smoke20_20261210/README.md)开始。保持固定一步作为关键对照。先用 623 张拟合集测三步相对一步的逐图收益和分数区分度，避免按这个 20 张小批次选阈值。三步局部像素波动作为质量结论的一部分保留。

2026-12-10 已准备 [MoGe-3 固定步数入口](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#首轮执行入口2026-12-10)。独立 CUDA 12.8 环境已就绪，首图 NYU 497 已实测并本地复算。固定 3 步重复和逐步导出超过像素容差。先定位该波动，再扩至 20 张。服务器安装位置见本机上下文。[首图证据](results/part3-improvement/moge3_smoke1_20261210/summary.json)

2026-12-03 接续见 [MoGe-3 实验方案](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md)。下一项实施工作是在协调好的 Linux GPU 上用独立环境跑固定 1 步与 3 步，从名单第一张 NYU ID 497 开始，再扩展到 20 张，核验米制输出及时间差。开发集角色与停止规则已登记，172 张确认集须留到阈值选定后。新模型尚无本项目实测结果。

2026-12-02 的最新调研见[强基线候选与实验设计](docs/parts/part3-improvement/SOTA_REVIEW_20261202.md)。如获确认，先验证一个前沿模型的 RGB-only 开发集输出与资源，再选择改进。

最新接续（2026-11-20）：先看[最终报告初稿和复现入口](reports/final/README.md)。Part 3 在 [PR 13](https://github.com/LI-115/AIAA3201-Project3/pull/13) 供审阅。后续从双人校阅与打包继续。请保留冻结结果和带外略退化的结论。

版本：2026-11-20。**Direction C 已冻结并完成 test654；全图和边界误差微降，带外微增。背景虚化已完成三个同焦点案例，待整合最终报告和提交材料。** 面向没有原聊天历史的新 AI。先读 [AGENTS.md](AGENTS.md)、[README](README.md)、[STATUS](STATUS.md)、[WORKLOG](WORKLOG.md)，再读任务对应 README。本文是项目背景与续做约束，不能代替当前人类请求；不要因旧计划自动启动昂贵运行、外发消息或公开仓库。

`main` 的 11 月 19 日历史汇总见[记录](worklogs/2026-11-19-main-sync.md)。次日 Direction C 接续于 `feat/nyu-edge-pilot`，以 [11 月 20 日工作记录](worklogs/2026-11-20-part3-local-edge.md)为准。

## 1. 项目及协作目标

AIAA3201 Introduction to Computer Vision 的两人课程 Project 3，主题是 Monocular Metric Depth Estimation & Video Consistency。当前路线是 StereoSGBM → DAV2-S 逐帧 → UniDepthV2 ViT-S / NYU → VDA-S 视频对照 → 一个改进及消融 → 简单深度应用 → CVPR 报告。使用冻结预训练模型，不从头训练。

仓库 `https://github.com/LI-115/AIAA3201-Project3`，用户要求私有；队友账号 `zzeng748`，分工仅建议，见 [协作约定](docs/collaboration/README.md)。最终课程要求公开，与当前私有状态分开记录；未经新的人类指令不自行公开。

## 2. 哪些已完成，证据有多强

| 部分 | 实际状态 | 证据及边界 |
|---|---|---|
| Part 1-A | 15 场景 StereoSGBM 全量 | 数值、逐场景配置/指标、环境和总览已归档 |
| Part 1-B | 正式70帧推理与双端产物审计PASS | 完整浮点已下载；[证据](results/part1b-framewise/README.md)；同源并排与AI静态检查完成，用户主观视频反馈已记录；非独占测速 |
| Part 2-A | dev795/test654 全量完成 | 服务器输出已下载；完整浮点预测本地逐张重算，与 CSV/summary 一致；预览已检查 |
| Part 2-B | 正式70帧/4窗口推理及双端产物审计PASS | 完整浮点已下载；[同源比较与检查范围](results/video-comparison70/README.md)；用户主观视频反馈已记录；报告图注/成稿待 |
| Part 3 | T04、T05 完成；冻结前 dev795 对照、冻结后一次 test654 | [开发](results/part3-improvement/dev795_local_edge_20261120/README.md)、[测试及局限](results/part3-improvement/test654_local_edge_20261120/README.md) |
| 应用 | 三个开发案例同焦点渲染，均已静态检查 | [应用证据](results/application/background_blur_20261120/README.md)，完整对比 PNG 留忽略 outputs，最终打包待做 |
| 中期视频内容 | 8页英文PPT初稿完成；含可编辑图表/备注/内嵌视频，无录音/成片/提交 | [内容方案](reports/midterm_video/CONTENT_PLAN.md)，用户给定11月17日周二中午12:00经Canvas交≤5分钟 |
| 最终报告与提交 | 未完成 | Canvas最终版本和最终截止仍待核对 |

双目场景等权 MAE 1.9743271652354983 px，覆盖率 0.7598080079388916。NYU dev：AbsRel 0.11794486779972206，RMSE 0.4303729397131201，δ1 0.8841730783020977；test：0.11453956481531853 / 0.39883948509610856 / 0.8922925037482797。不要把这些分数称为论文 benchmark 的完全复现。

## 3. 仓库与本机数据分开

新协作仓库只包含脚本、依赖清单、精简证据、README、工作日志；原完整实验目录保留不动。新目录中的脚本以自身所在根目录寻找数据/资产，不能以为使用旧解释器就自动找到旧数据。

数据、权重、third_party、envs、outputs、logs 均忽略。机器实际路径和连接方式仅见可选的本地 `LOCAL_CONTEXT.md`；干净 clone 不包含它。没有文件或已验证登录，不要声称能访问服务器。凭据手动/安全方式输入，不写入文档、命令历史或 Git。

恢复资产用 `python3 scripts/prepare_unidepth_assets.py --local-project <已有原项目路径>`，或省略参数从固定官方来源下载。之后按 [setup](docs/setup/README.md) 连接正确数据、复用原解释器。原环境不移动、不重建：UniDepth 通过父 framewise 环境继承 Torch。

2026-11-15存储更新：home旧路径现在经符号链接指向第二数据盘，原项目及解释器仍能读取；不要拆除原路径别名或据此搬动venv。用户重新认证后已核对554个选定科研文件，404已有本地副本、150个新增小文件补传并SHA核验。备份目录及完整映射见LOCAL_CONTEXT，[精简证据](results/preservation/20261115/README.md)。三套环境只保存freeze/pyvenv/基础Conda规格，**没有完整环境二进制备份**。未删任何服务器文件。shared数据/权重SHA匹配；如后续获指令清理，先核对活动会话/依赖，再处理明确的缓存和副本，不能把本轮备份范围扩为全home或可随意删除环境的许可。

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

2026-11-12再次认证成功，独立7cb6094快照和完整70PNG已传服务器，两原环境预检PASS。Mac tar附加AppleDouble曾被严格拒绝，改用可重现USTAR，未放宽校验。按用户要求等待空闲，在01:17和02:30两次独立稳定资源门禁后完成DAV2/VDA；加载阶段新进程出现，非独占。**两方法、服务器/本地审计和比较工具均完成，控制器已退出成功；不要重复启动。**

完整NPZ已下载，70输出全部有限float32，服务器/本地审计完全一致。新[比较证据](results/video-comparison70/README.md)含高层API时间/显存、相同PNG/manifest SHA、并排视频I/O和AI静态观察。AI查看70帧联系表及9张完整图，未播放视频；原summary视觉验收false保留。2026-11-15已收到当前用户视频观感：[独立反馈记录](results/video-comparison70/human_review_20261115.json)。DAV2闪烁更频繁，重叠物体时尤明显；VDA变化较平稳，远树可辨但不够清楚。限定为本片段一名用户的主观观察，未给帧号/播放设置/量化频率，不改写原summary/static_review.json或推导跨场景排名。审计中的summary SHA指原始未脱敏summary；入Git副本的机器路径转换和前后SHA有明确provenance。

VDA 已固定 commit `4f5ae23172ba60fd7bc11ef671cca678842c7072`、HF revision `256875362cff76724b920335dfb4b29dd611f66e`，权重 SHA `13379300b739e659f076a59d52e9801bd8d38c541a7e71f73bbca4dcfb013609`。`vda_assets.py` 严格验证47文件及权重；`setup_video_env.sh` 创建独立 `envs/video`，不继承冻结环境。CPU FP32、input_size98 / max_res224 的1/23帧真实输入已运行且审计通过。实际tensor为 `[1,32,3,98,168]`；23帧执行2窗口，内部填充不计源帧。官方相对预测重叠拟合/混合保持不变，不使用 GT。

2026-11-10早先免交互登录失败；随后用户在本机认证并明确确认短GPU验证协调，已复用SSH成功。`vda_smoke.py` 已有显式输入/强制源hash，严格权重校验和失败状态，**只允许 smoke**。现已完成独立Linux Python3.12.16、Torch2.5.1+cu121 / torchvision0.20.1+cu121；CUDA FP16 / 518、max_res640的1/23帧成功，tensor `[1,32,3,518,924]`，23帧峰值allocated约7.83GiB、reserved11.64GiB。未安装xFormers，保留官方fallback。计时无warmup且非独占，只作smoke记录。完整浮点/视频留忽略outputs，小型清单/审计/预览在results。

## 6. 下一步怎么做

**视频方向 A**：不重跑T02或正式DAV2/VDA。按[比较索引](results/video-comparison70/README.md)将用户反馈和AI静态截图整理入报告；两种证据来源分开，不能将20–22/45/69标为用户明确确认的帧号，也不能把树木观感归于未说明的方法或当作检测评分。已有一名用户主观复核，另一成员未记录；可独立复核，不为此阻塞T04。完整视频/浮点/联系表仍留忽略outputs，存储保全记录与环境位置保持；无活动GPU等待。

**NYU任务（建议人 B）**：保留 11 月 19 日[全图滤波初试](results/part3-improvement/dev795_edge_pilot_20261119/README.md)的负面结果。11 月 20 日用原预测的水平/垂直深度差 ≥0.05 m、两端点和半径 3 方窗确定修改范围，滤波半径 3、epsilon 0.0025、混合 0.5。只在 dev795 选阈值；[冻结文件](assets/diagnostics/nyu_local_edge_freeze_20261120.json)锁定代码/配置和开发证据后才读取 test654。本次测试全图 AbsRel 0.114539565 → 0.114454058，带内下降 0.425%，带外微增，不能声称无退化。

**接续动作**：读取[应用记录](worklogs/2026-11-20-background-blur.md)，将 #1426 椅背与 #0458 玻璃入口困难例纳入最终报告。完整 PNG 在 `outputs/nyu_dev_background_blur_20261120/`；若只拿到干净 clone，按日志用已核验 dev795 本地数据复现。保留冻结测试中带外微增和应用中轮廓混色的限制；不重跑基线、不回调参数。

不要为了开始任务重跑15场景/795/654已完成基线。不要同时实现多条研究路线、添加从头训练/额外大模型/复杂UI。应用暂定深度背景虚化，固定输入/焦点/参数对照改进前后。

**T07中期展示接续**：用户已进一步要求生成PPT，首版已交付。已完成[4分40秒分镜及素材入口](reports/midterm_video/CONTENT_PLAN.md)、约520词的建议英文旁白草稿。语言未被课程原文指定，实际语速/录制时长未验证。8个内容段落覆盖方法、15场景/NYU基线、同源70帧视频、诊断及未来计划；三实验分支并列，NYU是米制、视频是相对深度，不互比数值/性能。新要求是用户贴出的中期文本，原文没有时区，未访问Canvas；最终项目截止仍未知。[PPT初稿](reports/midterm_video/PPT_DRAFT.md)已完成：8页，原生表/诊断图、旁白备注及入页自动播放的正常/0.25x回放。全页渲染/PowerPoint版式检查、最终第5页正常/慢放实际观察通过。交付v2的路径/SHA在该索引；PPT含大媒体留忽略outputs，经对话交付；Git有生成源码/精简来源。下一步先确认署名和发言分段，试讲计时，再录音/剪辑；无成片/提交，计划4:40未经录制验证。不要借展示需求恢复T05/T06实验。

## 7. 执行与结束契约

1. 检查实际分支、未提交变化、当前人类任务和可用本地资源。保留他人修改。
2. 从已知状态继续，先做不受阻塞影响的工作。缺课程素材不阻塞源码准备或开发诊断。
3. 运行适当检查。基础CPU检查入口见 [README](README.md)，完整NYU重算另需数据/预测。
4. 新实验保存实际命令、版本、配置、输入哈希、split、原始数值、时间/显存及失败状态。没有产物不能标完成。
5. 更新相关README、STATUS、WORKLOG和一个 [session log](worklogs/README.md)。交接写清改了什么、证据位置、没做什么及下一条可执行动作。

可直接给新AI的提示词见 [docs/ai](docs/ai/README.md)。


## 队友阅读入口（2026-11-16）

已创建[中文导读源稿](docs/team_guide/README.md)和[6页PDF](output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf)，便于分享给队友。按知识点/四方法/指标/实图/诊断/误区阅读；不是新实验或正式报告。素材与14处数值核验、PDF SHA见[导出记录](docs/team_guide/guide_manifest.json)，复建方法见[构建说明](docs/team_guide/BUILD.md)。完整媒体仍按原规则留忽略outputs；原始预测、14冻结脚本、46份历史JSON未改变。

## 2026-11-16最新展示与数据范围

此段为v4历史。当前改用下文2026-11-17的v5。原[10页署名/多图PPT](reports/midterm_video/PPT_VISUAL_REVISION.md)保留。封面KamSeng LEI/50024680与Zixiang Zeng/50026535按用户顺序，不推断A/B分配。共18图片对象、两张新画廊、两表/两图和10页新讲稿；视频移第7页，正常/慢放已在PowerPoint观察。下一步试讲计时与录制，尚无成片/提交。

[共享包核查](reports/midterm_video/DATASET_SCOPE_REVIEW.md)已完成：用户指Downloads中的project3_depth，对应教师共享目录公告；非专属Part3新训练集。BMX80/tennis70只有RGB和0/255前景mask，没有米制深度GT；核心Middlebury/NYU/视频已用于基线。只能作为后续可选定性/应用素材，不能把mask当深度或混进正式70帧。旧NYU不匹配已验证好文件；继续使用redownload匹配副本。本轮不登录GPU/不训练；若未来研究训练数据，先设计dev内固定训练/验证子集及预算，区分数据量对照与跨数据集对照，完整test654仍不参与选参。

## 2026-11-17当前展示接续

优先使用[逻辑修订v5](reports/midterm_video/PPT_NARRATIVE.md)及[NARRATION_STORY_EN](reports/midterm_video/NARRATION_STORY_EN.md)。主线目标—方法—证据—诊断—局限—验证，NYU材料连贯后再转视频，第8页电影、9页局限、10页未来；共10页/计划280秒，最后75秒突出结尾。17图片对象、4表/2图/2工作簿、10页备注，最终v5原生检查第9/10页与正常/0.25x播放。路径/SHA与范围见[清单](reports/midterm_video/ppt_narrative_20261117.json)。姓名学号保持用户顺序，无A/B映射。

下一步两人试讲计时和分段，再录制≤5分钟成片、核对Canvas回执。优化只是一项未测假设：RGB引导局部细化，dev对照/去引导消融并检查全局伤害，冻结后才full test654与固定虚化应用；BMX/tennis仅可选后续定性素材。没有开展这些实验，禁止因演示计划自动恢复T05/T06。旧PowerPoint窗口可能含用户未保存编辑，本轮未保存/关闭它；新文件是独立输出。

## 2026-11-17评论小修后的最新接续

优先使用[小修v6](reports/midterm_video/PPT_REVIEW_FIXES.md)、[NARRATION_REVIEW_EN](reports/midterm_video/NARRATION_REVIEW_EN.md)及[清单](reports/midterm_video/ppt_review_fixes_20261117.json)。保留v5顺序/10页，补方法原理、Shelves真实左右输入、UniDepthV2后处理目标/对应RGB+冻结深度、诊断一句话、指标方向和黄色裁剪框说明。第2页40秒，第5/7页12/13秒，最后75秒不变，总计划280秒。旧版和数据/预测/脚本不改动，无新实验。

下一步按新备注试讲计时后录制；第8页要在新放映中顺序进入，正常/慢放已实际观察。快速跳过8页再倒回没有自动重播，重播请结束再重新放映。其他播放器和最终录屏未验，暂无成片/Canvas回执。拟议方法是深度后处理，不是训练；只在dev795选方案，冻结后才full test654，当前仍不得恢复T05/T06。


## 2026-11-19 GitHub同步

现有Part3初试代码、配置、2,385行精简结果和日志统一保存于 `feat/nyu-edge-pilot`，基于 `docs/midterm-qa` 的4d29c89。同步时已核对远端基线一致，复核归档/配置/runner/协议SHA及逐图均值；未重跑初试或启动后续局部门控实验。当前配置带外条件失败的结论保留，不能把本次提交当作方法冻结或测试验收。
