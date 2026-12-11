# 项目状态与待办

2026-12-11 [报告首页恢复初版跨栏横向架构图](worklogs/2026-12-11-final-report-wide-workflow.md)，最终提交 ZIP 已更新并核验。报告和复现材料从公开提交分支提供。

2026-12-11 按 Canvas 的单包要求与 Project 3 专项指引，已生成并解压核验 [单个提交 ZIP](worklogs/2026-12-11-canvas-final-submission-zip.md)。截止 2026-12-11 23:59，以 Canvas 显示时区为准。GitHub 已公开，摘要链接已在未登录浏览器验证；Canvas 上传待办。

2026-12-11 完成[提交版报告与复现材料](reports/final/README.md)的最后一轮修改，分支为 `submission/project3-final`。公开可见性由仓库所有者确认，Canvas 提交待办。见[本轮记录](worklogs/2026-12-11-final-report-submission-review.md)。

2026-12-11 完成 [H+ 正无穷映射到 10 m 的补充评估](results/part3-improvement/depthpro2h_posinf10_20261211/README.md)。复用 654 张预测，三组成绩和配对区间已核验。原协议失败记录保留。

2026-12-11 [Depth Pro 2 H+ 外部对照](results/part3-improvement/depthpro2h_test654_20261211/README.md)已导出完整 test654。开发图 497 通过；测试 5 图包含正无穷，按冻结协议无法报告 H+ 分数。MoGe-3 复用归档并复核配对区间。

2026-12-11 已更新 [最终报告 Part 3](reports/final/README.md)，说明 MoGe-3 的同协议选型依据、冻结模型后的校准贡献，以及在相同 654 张原始预测上验证 14.19% 降幅的办法。PDF 已重编译和检查。见 [记录](worklogs/2026-12-11-final-report-part3-claims.md)。

2026-12-11 已生成并解压核验 [深度结果提交包](worklogs/2026-12-11-depth-results-submission-package.md)。本地 `outputs/submission/depth_results.zip` 包含同源 70 帧三列视频和三组 MoGe-3 同焦点虚化。Canvas 提交待办。

2026-12-11 已完成 [MoGe-3 加单倍率效率对照](results/part3-improvement/moge3_calibration_efficiency_20261211/README.md)并更新最终报告。开发图端到端未测出明确增加，峰值显存相同；单独校准耗时 0.0345 ms。

2026-12-10 已完成 [MoGe-3 单倍率同焦点背景虚化](results/application/moge3_calibration_blur_20261210/README.md)并更新最终报告图 6。配对效率实测和演示打包仍待。

2026-12-10 已更新 [最终报告 Part 3](reports/final/README.md)并重新编译、核验 PDF。正式改进为冻结单倍率。后续可补同焦点 MoGe-3 应用与配对效率实测，另需演示打包及作者校阅。

2026-12-10 已完成 [冻结单倍率的最终 test654 评价](results/part3-improvement/moge3_single_scale_test654_20261210/README.md)。相对原始一步，全图、带外和边界带 AbsRel 分别下降 14.19%、15.85%、7.14%。参数保持冻结。

2026-12-10 已冻结 623 张拟合参数并完成 [172 张场景留出确认](results/part3-improvement/moge3_calibration_confirm172_20261210/README.md)。两种校准的全图、带外和边界带 AbsRel 均值都低于原始，单倍率全图与带外点估计更低。test654 留出。

2026-12-10 已完成 [623 张浮点导出及五折校准](results/part3-improvement/moge3_fit623_calibration_20261210/README.md)。两参数相对原始一步全图、带外、边界带 AbsRel 分别下降 16.47%、17.96%、9.17%。只完成拟合集阶段，尚无最终参数，确认集和测试集留出。

2026-12-10 已实现 [固定一步浮点导出与五折校准入口](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#单调米制校准的拟合集实验)。合成验证通过，服务器已就绪。A6000 仅余 435 MiB，待释放显存启动真实 623 图导出和折外比较。

2026-12-10 完成 [MoGe-3 固定一步剩余误差诊断](results/part3-improvement/moge3_fixed1_residuals_20261210/README.md)。623 张带外贡献 80.11%，现有 20 张原始深度提示尺度低估与远距压缩。下一阶段候选为单调深度校准，尚无方法实测。

2026-12-10 已完成 [三模型 623 张同图对照](results/part3-improvement/nyu_fit623_model_comparison_20261210/README.md)及 MoGe-2 原始预测独立复算。在相同 NYU 协议下，MoGe-3 固定一步的全图和边界带 AbsRel 最低，继续用作改进基线。留出集保持未运行。

2026-12-10 已完成 [三步受益图分析](results/part3-improvement/moge3_fit623_characteristics_20261210/README.md)。RGB 排名在拟合集比第一步变化量更能挑到受益图，但误差仍未低于固定一步。固定一步为基线，留出集未使用。

2026-12-10 已完成 [MoGe-3 623 张拟合集实验](results/part3-improvement/moge3_fit623_20261210/README.md)。三个预定分数门槛的边界带误差均高于等预算随机期望，保留固定一步，未选阈值。留出确认集和 test654 未运行。

2026-12-10 已编写并上传 [623 张拟合集收集与分析入口](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#623-张拟合集执行入口)，本地数据预检通过。服务器可访问，GPU 显存不足时暂停启动。

2026-12-10 已定位 MoGe-3 三步重复波动，并完成 20 张固定步数对照。一步平均耗时低 29.35%，三步在全部 20 张超出原像素容差。拟合集早停规则尚待验证。[实测证据](results/part3-improvement/moge3_smoke20_20261210/README.md)

2026-12-10 已实现 [MoGe-3 固定步数验证入口](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md#首轮执行入口2026-12-10)，并通过首批 20 张的本地数据预检。独立 CUDA 12.8 环境安装通过，NYU 497 的固定一步和三步已产出米制结果并本地复算。三步重复存在像素差异，需诊断后再扩至 20 张。[首图证据](results/part3-improvement/moge3_smoke1_20261210/summary.json)

2026-12-03 已完成 [MoGe-3 逐图早停实验设计](docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md)并核验 dev795 的场景划分。623 张选规则，172 张独立确认，首批 20 张均来自前者。新模型部署和推理待做，当前已完成的改进仍为 Direction C。

2026-12-02 已完成[强基线与改进方向调研](docs/parts/part3-improvement/SOTA_REVIEW_20261202.md)。新基线和候选改进尚未执行。

[最终报告英文初稿](reports/final/README.md)已编译为 6 页正文和 1 页文献。Part 3 结果 4a81d89 已推送，[PR 13](https://github.com/LI-115/AIAA3201-Project3/pull/13) 待审。下一步为作者校阅、演示包和最终提交。

最后更新：2026-11-20，Asia/Shanghai。Direction C 和同焦点背景虚化在 `feat/nyu-edge-pilot` 上完成，基于 `main` 的 065eae4。历史见 [WORKLOG](WORKLOG.md)。

## 已完成

- [x] 原始工作线审查，确认模型、数据和课程 NYU 协议。
- [x] Middlebury trainingQ 15 场景数据核验，StereoSGBM 全量实验、视差转米、覆盖率与可视化。
- [x] Depth Anything V2-Small 固定源码/权重，服务器单帧成功；证据仅为返回日志，未取回其预览。
- [x] 排查 NYU 损坏副本，重新下载后全量读取 1,449 样本并核验上传哈希。
- [x] UniDepthV2 单图 → 20 图 → 795 开发图 → 654 测试图；完整预测本地重算通过，模型和协议冻结。
- [x] 建立私有GitHub仓库并推送，分部分README、工作记录、AI迁移说明和提示词齐全；本地与GitHub CPU检查通过，详见工作日志。

- [x] T02 本地准备阶段：VDA 官方离线 Small 源码/权重固定并实际下载校验，独立 Python 3.12 环境，CPU FP32 小尺寸 1/23 帧 smoke 及独立 I/O 审计通过；[证据](results/part2b-video/README.md)。不等于服务器或正式视频完成。

- [x] T02服务器验收：独立Linux/CUDA12.1、默认518的FP16单/双窗口成功，原始浮点已下载；服务器原视频审计与本地精确PNG审计PASS，跨平台解码差异单独归档。

- [x] 2026-11-11视频帧数口径澄清：用户转述老师答复，正式取min(源帧数,100)，当前70帧可用；[来源](assets/video/course_protocol_20261111.json)。
- [x] 正式共享输入准备：全源扫描70帧、生成并重读验证70张无损PNG；DAV2/VDA严格源码、权重及输入预检PASS。两模型随后均完成正式70帧并通过双端审计。

## Part 3 当前范围

中期按要求停在[T04 诊断](results/part3-diagnostics/README.md)，11 月 19 日完成[全图引导初试](results/part3-improvement/dev795_edge_pilot_20261119/README.md)。11 月 20 日用户确认 Direction C，完成[局部细化 dev795 对照](results/part3-improvement/dev795_local_edge_20261120/README.md)，选定预测跳变阈值 0.05 m，锁定后一次性完成[完整 test654](results/part3-improvement/test654_local_edge_20261120/README.md)。全图和边界带 AbsRel 分别下降约 0.075% 和 0.425%，带外增加 0.00001078。随后完成[同焦点背景虚化](results/application/background_blur_20261120/README.md)：三个开发案例，整图差异小，玻璃入口细边缘混色仍在。未据测试改方法。

## 当前任务

| ID | 任务 | 状态 | 建议负责人 | 完成标准 |
|---|---|---|---|---|
| T01 | 确认课程版本、截止日期和视频帧数口径 | 帧数已澄清；中期视频截止用户已提供11月17日周二中午12:00，最终版本/截止待核对 | 两人共同，A 汇总 | 记录说明来源及日期，锁定视频和帧清单 |
| T02 | 固定并准备 Video Depth Anything-Small | 已验收：Linux独立环境、CUDA FP16 / 518的1/23帧及双端审计 | A；本轮 AI 完成准备与验证 | 固定 commit/权重哈希，服务器最小输入验证 |
| T03 | 正式同源70帧 DAV2 与 VDA 对照 | 两模型/审计/并排及AI静态检查完成；11月15日一名用户主观视频反馈已记录，报告整理待 | A，B 复核 | 同一帧清单、原始深度、固定色图、视频、性能记录 |
| T04 | NYU 开发集误差诊断 | 已完成；固定统计/6案例/研究假设，用户中期停点已达到 | B | 仅开发数据的问题记录、代表案例、明确研究假设 |
| T05 | 一个改进、消融与最终评价 | Direction C 开发对照、冻结、完整测试完成；带外轻微退化已记录 | B，A 复核 | 基线、机制对照、冻结参数、完整最终评价 |
| T06 | 背景虚化应用 | 3 个固定案例、12 张 PNG 和设置已核验；最终打包待做 | B，A 复核展示 | 固定焦点/设置、原始与改进输出、失败例 |
| T07 | 报告、文献、演示与复现 | 中期10页评论小修v6完成，方法原理/改进对象已明确，最后75秒专讲局限/未来验证；含备注/可编辑图表/内嵌视频，录制/提交未做 | 两人共同 | 课程格式和提交清单逐项核对 |
| T08 | 协作配置 | 私有仓库已推送；zzeng748的write邀请已发送待接受，分工待确认 | 两人共同 | 接受邀请、确认分工、建立首个任务分支 |

这里 A / B 是建议任务标签，未声称实际成员姓名或已分配。两人确认后更新 [协作约定](docs/collaboration/README.md)。

## 已冻结的基线

| 部分 | 正式结果 | 证据 |
|---|---|---|
| Part 1-A | MAE 1.974327 px；覆盖率 0.759808 | [结果](results/part1a-stereo/README.md) |
| Part 2-A dev | 795；AbsRel 0.117944868；RMSE 0.430372940；δ1 0.884173078 | [结果](results/part2a-nyu/README.md) |
| Part 2-A test | 654；AbsRel 0.114539565；RMSE 0.398839485；δ1 0.892292504 | [冻结记录](results/part2a-nyu/completed_baseline.json) |

Part 1-B/2-B均有正式70帧预测、固定色标视频、性能/环境记录及双端审计；[并排结果与AI静态检查](results/video-comparison70/README.md)已完成；用户主观视频反馈已记录，报告图注/成稿仍待。早先CPU/CUDA单/双窗口仍是smoke；新规则不将旧smoke自动重分类。开发集完整预测已可用于诊断，测试数据不参与方法选择或参数搜索。

## 本轮资源核验与接续

GitHub授权可用，仓库保持私有；视频阶段在 `feat/vda-preparation`、草稿PR #1，存储保全另用分支；两次接手工作区均干净，未发现其他视频任务占用记录。本地原实验数据、UniDepth 权重与 dev/test 浮点预测文件存在；本轮不重读 NYU 全集、不重算冻结基线。本机为 macOS arm64。早先BatchMode登录失败后，用户手动认证并确认GPU协调，现已成功复用SSH；在独立快照/独立Python3.12.16环境完成CUDA验证，未移动原环境。A6000仍有其他用户常驻服务，未建立独占状态。

T02的历史1/23帧smoke保留；Mac/Linux同MP4的RGB差异已留证。本轮2026-11-12恢复认证，将同一完整70PNG便携传至独立7cb6094代码快照，两原位环境严格预检PASS。按用户要求等待GPU空闲，在01:17/02:30通过各自稳定空闲门禁后串行完成DAV2/VDA；加载时出现新进程，不声称独占或无干扰测速。控制器已完成，无待启动GPU任务。

两份完整NPZ已下载，分别重新读取全部70输出并核验原始float32/有限性/顺序/FPS/输入与预测hash，服务器/本地审计JSON完全一致。并排70帧/24FPS视频和14张联系表生成，全部静态帧与9张完整图已由AI检查；原始summary保留visual_acceptance_completed=false，记录的是运行时状态；11月15日新人工反馈另存，不改写历史。[正式证据及限制](results/video-comparison70/README.md)。观察到20–22局部外观变化在VDA较缓，但无GT/运动补偿，不作全片稳定性或质量排名。

2026-11-15用户反馈：中间DAV2闪烁较右侧VDA频繁，尤其物体重叠时，VDA变化更平稳；远树可辨但不够清楚。[直接反馈及范围](results/video-comparison70/human_review_20261115.json)限定为一名用户/本片段主观观察，无明确帧号或量化频率，不视为泛化/精度证明。T04随后已完成，图表/案例与解释见诊断索引；中期停止于诊断，未来再接续实际改进。当前无GPU任务，不重跑两模型或冻结NYU/双目；T05/T06按用户要求留待之后。原环境位置、完整预测及机器资源记录见忽略LOCAL_CONTEXT。

## T04诊断完成及中期停点

使用原始dev795预测，仅对dev GT读取区域统计，RGB只读取6个固定规则案例。诊断前计划提交baa9de6，数据/划分/预测SHA匹配；全图AbsRel/RMSE/δ1与既有CSV/summary差异0。条件深度分组、GT跳变带、符号偏差与六张图已检查；原始脚本/指标/预测未改变。没有test GT/RGB行或test预测分析，没有新推理、拟合、搜索或消融。[结论与范围](results/part3-diagnostics/README.md)。

中期可展示四项基线、视频主观反馈和开发集诊断。当前任务到此结束；实际改进、机制消融及新的最终测试留待之后恢复，不按旧工作线自动启动。

## 2026-11-15存储核验

接手分支74af1b3干净。初次认证失效，用户重新登录后实际SSH可用；home旧路径已链接disk2，原项目存在。实查disk1/disk2/系统盘分别约440.61/646.82/12.92GiB可用，home仍约26.95GiB。不能沿用通知中的旧满盘数值，也不能因迁移就假定符合home配额。

只读本地检查376文件、136冻结SHA匹配；远端选定554个科研结果/代码/日志/元数据文件，404个已有本地内容、150个共1,169,941字节已补传并逐文件大小/SHA验证。三套环境清单/基础Python元数据已保存；共享NYU/划分/视频/三模型权重6项SHA匹配。[证据和范围](results/preservation/20261115/README.md)。本轮没有删除服务器文件、移动环境或运行GPU；不是全home/环境二进制备份。后续清理目标需另明确，framewise/UniDepth父子依赖保持原位。本次存储保全不改变实验完成度；其后的人工反馈更新见上述独立记录。

## T07中期PPT初稿

2026-11-16已按4:40分镜生成8页英文初稿，含2张可编辑表、2张可编辑诊断图/Excel快照、8页旁白备注和自动播放的正常/0.25x同源70帧展示。[交付、源码与检查范围](reports/midterm_video/PPT_DRAFT.md)。全页渲染和PowerPoint版式检查完成，最终第5页正常/慢放已实际观察；PPT留忽略outputs并由对话交付，代码/精简素材/交接同步Git。首版当时尚未补署名；现已补入见后续修订，录音、成片或Canvas提交未做；录制时长未验证。无新科研实验，T04停点不变。

## 队友中文导读

2026-11-16已将知识点、Part1/2任务和结果整理为[Markdown源稿](docs/team_guide/README.md)及[6页可转发PDF](output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf)。配实际双目/NYU/视频/诊断图、公式例子、14处自动核对数值与常见误区，全部页面已渲染检查，中文字体已嵌入。读物不替代正式报告或Canvas要求，未新增实验；T04停点不变。

## 仍未知

Canvas最新PDF及最终项目确切截止日期、最终署名和具体分工。中期视频要求由用户本轮提供，见[来源记录](reports/midterm_video/requirements_20261115.json)；未独立访问Canvas。队友 GitHub 账号已知为 zzeng748，邀请接受状态以 GitHub 为准。A6000 为两人共享；速度记录不是独占 GPU 状态的证明。

## 2026-11-16署名、多图与共享包核查

[10页修订版](reports/midterm_video/PPT_VISUAL_REVISION.md)已补用户提供的两组姓名/学号，图片对象9增至18，新增双目/NYU画廊，视频移第7页并实际检查播放。4:40仍是计划，录制/提交未做；先前8页及队友导读保留。

用户明确额外数据指共享服务器公告对应的本地project3_depth。本轮核对核心6文件SHA、Middlebury目录与150帧RGB/mask：核心数据已用于Part1/2，BMX80/tennis70仅有RGB/0-255二值mask，无米制深度GT，不能直接做第二深度训练集。根目录旧NYU不匹配好文件，redownload匹配。[证据与训练比较条件](reports/midterm_video/DATASET_SCOPE_REVIEW.md)。无新推理/训练/选参，T04科研停点保持；共享服务器/Canvas公告仅用户转述，本轮未登录。

## 2026-11-17演示逻辑与结尾修订

当前推荐[10页v5](reports/midterm_video/PPT_NARRATIVE.md)：目标/方法→双目基础→NYU量化/案例/诊断→视频→独立局限/未来两页，最后75秒强调尚未解决的问题与一个待验证候选。保留署名、17图片对象和同源电影（第8页）；全页渲染、最终PowerPoint第9/10页与正常/慢放通过。4:40为计划，需试讲计时；没有录音/成片/提交，也没有新实验。T04停点与dev/test约束保持。

## 2026-11-17评论小修v6

当前推荐[评论小修v6](reports/midterm_video/PPT_REVIEW_FIXES.md)：补方法原理/真实左右输入、UniDepthV2后处理对象/RGB与深度输入/全图及区域误差和额外耗时；强化诊断发现、指标方向/解释和黄框说明，播放提示移备注。10页/计划280秒，方法页40秒，案例页12/13秒，结尾75秒。全页PNG、最终原生2/4/6/7/8/10页与顺序入页正常/慢放已检查；快速跳过再倒回不会自动重播，需重新放映。没有新科研实验或录制/提交，T04停点不变。

## 2026-11-17答辩准备

按第6版和已有证据整理[16个中英问答](reports/midterm_video/MIDTERM_QA.md)，含可练习英文回答、局限及证据入口；重点是贡献、边界20%误差占比、改进输入/对照、视频定性范围、dev/test隔离及跨组校准比较。属于准备材料，不是已发生现场问答；没有改PPT、重新分析完整预测或新增实验，T04停点保持。


## 2026-11-19主分支汇总

用户明确要求更新main。合并前已获取远端，确认最新docs/midterm-qa为4451bce（含PR #12的合并记录），当时13个远端分支头均在其祖先链上；其文件树与此前核验的6da71cc相同。本地main从9d34940快进，保留全部阶段代码/结果/文档及提交历史；补充本次汇总入口和分支约定。[工作记录](worklogs/2026-11-19-main-sync.md)。

七项CPU协议/契约/归档检查通过，无GPU推理、完整数据评价或方法选参。14冻结脚本和46份历史JSON不变，Part3初试失败条件保持。完整大文件不入Git；旧分支未批量删除，后续从最新main开始任务、阶段验收后同步回来。
