# 项目工作记录

[2026-12-11 · 报告首页跨栏实验架构图](worklogs/2026-12-11-final-report-wide-workflow.md)。

[2026-12-11 · Canvas 最终提交 ZIP](worklogs/2026-12-11-canvas-final-submission-zip.md)。

[2026-12-11 · 最终提交版报告与仓库整理](worklogs/2026-12-11-final-report-submission-review.md)。

[2026-12-11 · Depth Pro 2 H+ 正无穷截断敏感性分析](worklogs/2026-12-11-depthpro2h-posinf10.md)。

[2026-12-11 · Depth Pro 2 H+ 同协议对照](worklogs/2026-12-11-depthpro2h-test654.md)。

[2026-12-11 · 最终报告 Part 3 选型与贡献说明](worklogs/2026-12-11-final-report-part3-claims.md)。

[2026-12-11 · 深度结果提交包与解压验收](worklogs/2026-12-11-depth-results-submission-package.md)。

[2026-12-11 · 冻结单倍率效率对照](worklogs/2026-12-11-moge3-calibration-efficiency.md)。

[2026-12-10 · MoGe-3 同焦点背景虚化及报告更新](worklogs/2026-12-10-moge3-calibration-blur.md)。

[2026-12-10 · 最终报告 Part 3 单倍率更新](worklogs/2026-12-10-final-report-part3-calibration.md)。

[2026-12-10 · MoGe-3 固定一步与冻结单倍率最终 test654](worklogs/2026-12-10-moge3-single-scale-test654.md)。

[2026-12-10 · 冻结校准参数与 172 张独立确认](worklogs/2026-12-10-moge3-calibration-confirm172.md)。

[2026-12-10 · 固定一步 623 张浮点导出与分场景五折校准](worklogs/2026-12-10-moge3-fit623-calibration-results.md)。

[2026-12-10 · 固定一步浮点导出与五折校准准备](worklogs/2026-12-10-moge3-calibration-preparation.md)。

[2026-12-10 · 固定一步剩余误差与校准方向](worklogs/2026-12-10-moge3-fixed1-residuals.md)。

[2026-12-10 · UniDepthV2、MoGe-2 与 MoGe-3 的同图对照](worklogs/2026-12-10-nyu-fit623-model-comparison.md)。

[2026-12-10 · 三步细化受益图与 RGB 判据分析](worklogs/2026-12-10-moge3-fit623-characteristics.md)。

[2026-12-10 · MoGe-3 623 张续算判据实验](worklogs/2026-12-10-moge3-fit623-results.md)。

[2026-12-10 · MoGe-3 拟合集判据验证准备](worklogs/2026-12-10-moge3-fit623-preparation.md)。

[2026-12-10 · MoGe-3 重复波动定位和 20 张图对照](worklogs/2026-12-10-moge3-repeat-and-smoke20.md)。

[2026-12-10 · MoGe-3 固定步数验证入口和输入预检](worklogs/2026-12-10-moge3-smoke-preflight.md)。

[2026-12-03 · MoGe-3 实验设计及 795 张开发图的场景划分](worklogs/2026-12-03-moge3-experiment-design.md)。

[2026-12-02 · 强基线调研与候选研究设计](worklogs/2026-12-02-sota-review.md)。

[2026-11-20 · Part 3 推送、PR 13 和英文最终报告初稿](worklogs/2026-11-20-final-report-draft.md)。

所有时间按证据日期说明。以下2026-11-10以前的记录为**2026-11-10依据已有产物重建**，不代表当日实时书写，也不追溯分配给两位成员。Git从仓库初建开始，不伪造历史commit。

## 历史里程碑（重建）

| 日期 / 阶段 | 实际工作与结论 | 可核查证据 |
|---|---|---|
| 2026-11-03起，早期基线阶段 | 审查课程工作线；准备Middlebury 15场景；修正PFM scale理解后保留正确基线，错误结果不进入正式表 | [历史工作线](docs/history/EXPERIMENT_WORKFLOW.md)、[双目结果](results/part1a-stereo/README.md) |
| 2026-11-03–04 | 服务器DAV2网络故障处理、源码/权重固定、单帧CUDA成功；仅日志证据，非100帧 | [单帧记录](results/part1b-framewise/smoke_user_report.json) |
| 2026-11-04 | 指定过山车70帧经独立解码、官方文件及DAVIS清单确认；人类保留100帧目标 | [素材核查](reports/VIDEO_100_FRAME_CHECK.md) |
| 2026-11-05 | NYU旧文件损坏；重下载后完整读取1449样本并核对传输哈希；UniDepth单开发图通过 | [数据核验](assets/nyu_data_validation.json) |
| 2026-11-06 | 20开发图及协议审查，冻结UniDepth代码/权重/协议，测试前记录存在 | [冻结](results/part2a-nyu/pre_test_baseline_freeze.json) |
| 2026-11-10 | 服务器dev795/test654运行完成、完整预测传回，本地逐图重算匹配；前20开发图一致，预览检查 | [完成基线](results/part2a-nyu/completed_baseline.json)、[审计索引](results/part2a-nyu/README.md) |

## 2026-11-10 · 协作仓库初建

按用户要求创建独立协作目录，保留原始实验；导出14个未改动脚本和精简证据，增加分部分README、状态/协作/日志规范、AI迁移文档及5份提示词、CPU检查入口。用户指定私有仓库、队友账号 `zzeng748`。建议分工尚未确认。

已创建并推送 [私有GitHub仓库](https://github.com/LI-115/AIAA3201-Project3)，首次提交`d96015b`的GitHub Actions全部通过，本地干净clone的CPU检查也通过。已发送`zzeng748`的write协作者邀请，待接受。实际验证、提交和访问配置详见 [本次session log](worklogs/2026-11-10-repository-bootstrap.md)。大文件、环境、完整预测和私有连接信息不进入Git。

## 2026-11-10 · T02 VDA本地准备阶段

Codex在 `feat/vda-preparation` 固定官方离线Small源码/权重并实际下载校验，新增独立环境、严格输入hash的smoke入口及CPU契约/独立I/O审计。CPU FP32小尺寸1/23真实帧验证通过；未运行服务器GPU或正式100帧。冻结基线/原环境保留，NYU不重跑。[本次session log](worklogs/2026-11-10-vda-preparation.md)、[结果证据](results/part2b-video/README.md)。

## 2026-11-10 · T02服务器CUDA验收

用户完成SSH认证并明确确认GPU协调后，Codex在独立Linux环境完成默认518输入、FP16 autocast的1/23真实帧单/双窗口验证；服务器审计通过，完整预测与无损精确输入传回本地复核通过。发现并量化Mac/Linux视频解码RGB差异，保留失败记录，新增显式PNG审计模式；不放宽hash、不重跑模型。T02现已验收，正式100帧仍待素材与共享输入入口。[本轮session log](worklogs/2026-11-10-vda-cuda-validation.md)、[GPU证据](results/part2b-video/README.md)。

## 2026-11-11 · 老师澄清帧数与共享70帧准备

用户转述老师规则为min(真实源帧数,100)，指定过山车正式使用全部70帧，素材数量阻塞解除。已生成并重新核验70张共享RGB PNG，新增两模型同一PNG/manifest的严格入口及审计，两个模型资产/输入CPU预检通过；新GPU分支尚未运行，当前SSH复用认证失败。历史smoke、原14脚本和46份JSON证据保持原样。[本轮记录](worklogs/2026-11-11-video-rule-and-shared-inputs.md)、[规则来源](assets/video/course_protocol_20261111.json)、[70帧证据](results/video-inputs/README.md)。

## 2026-11-12 · 正式70帧双模型与双端审计

用户重新认证成功，代码与完整70PNG已传入独立服务器目录，两个原环境全部输入/模型资产预检PASS。修复Mac tar的AppleDouble打包问题，新增可重现USTAR、只读空闲门禁和先审计再生成的并排工具，CPU夹具测试通过。随后等到空闲完成DAV2正式70帧，完整浮点下载及服务器/本地审计完全一致；VDA前再次等待资源，02:30完成正式70帧/4窗口及双端审计。并排视频、全部静态联系表检查和有限案例分析已归档；人工播放待。[正式比较](results/video-comparison70/README.md)、[本轮记录](worklogs/2026-11-12-formal-video-comparison.md)。

## 2026-11-15 · 服务器空间核查与补备份

收到用户转发的满盘通知，实际登录发现home已链接至第二数据盘，原项目仍在，当前空闲与通知快照不同。核验本地376文件/136冻结SHA；服务器选定554科研文件中404已有本地内容、150个独有小文件已补传并验证大小/SHA，环境规格同时保存，未删除或搬动任何服务器文件/环境。[本轮日志](worklogs/2026-11-15-storage-preservation.md)、[保全证据与清理条件](results/preservation/20261115/README.md)。完整清单和备份位置仅见忽略LOCAL_CONTEXT；不是全home或完整环境二进制备份。

## 2026-11-15 · 用户视频主观复核反馈

用户直接反馈：DAV2闪烁比VDA频繁，物体重叠处尤明显，VDA变化更平稳；远树可辨但不够清楚。已独立保存原话、视频SHA、面板对应及证据范围，补入可用于报告的定性文字。原始运行/AI静态审查JSON与基线保持不变；未把主观观感写成量化频率或精度结论。[反馈](results/video-comparison70/human_review_20261115.json)、[本轮记录](worklogs/2026-11-15-video-human-review.md)。

## 2026-11-15 · 中期开发集诊断，完成后停止

按用户中期范围，用已有dev795预测完成距离/GT跳变带/符号偏差统计与6个固定案例。计划先提交baa9de6，诊断全图口径与冻结CSV/summary差异0；跳变带较难但仅贡献约20%已有AbsRel，近远分组与filled-GT外观局限也已记录。留下一个以后可验证的局部边界假设，没有算法实现/选参/消融/新测试评价。[诊断材料](results/part3-diagnostics/README.md)、[本轮记录](worklogs/2026-11-15-dev795-diagnosis.md)。**T04已完成，当前按用户要求停止，实际改进和实验以后进行。**

## 2026-11-15 · 中期视频内容与分镜规划

根据用户贴出的要求，规划8段共4分40秒，约71%时间展示已有结果和诊断；整理建议英文旁白、素材入口及要求来源。中期截止为11月17日周二中午12:00，每组Canvas交≤5分钟视频，原文无语言/时区。四方法按三实验分支并列，未来改进明确为计划。[内容方案](reports/midterm_video/CONTENT_PLAN.md)、[本轮记录](worklogs/2026-11-15-midterm-video-content.md)。只做内容规划，未生成PPT、录音、成片、提交或新实验。

## 2026-11-16 · 中期PPT初稿

按既定8段/4:40内容生成英文PPT，含2表、2诊断图/内嵌Excel、8页旁白备注及第5页正常/0.25x自动回放。已有科研结果逐字节复用或作为显示舍入值；没有新推理/选参/测试评价。全页渲染、PowerPoint版式与最终视频正常/慢放已检查，交付v2；PPT含大媒体留忽略outputs，源码/精简资产与记录同步Git。[交付索引](reports/midterm_video/PPT_DRAFT.md)、[本轮日志](worklogs/2026-11-16-midterm-ppt-draft.md)。尚未录音/成片/提交；下一步审阅、补署名与试讲计时，科研仍停T04。

## 2026-11-16 · 队友中文导读与PDF

按用户要求，将已有解释整理为6页中文导读：四方法/三分支、双目公式、NYU指标、同源视频、dev诊断和讨论自查，复用4张已有图。Markdown为内容源，ReportLab导出嵌入中文字体PDF；14处显示数值与归档自动核对，6页渲染已逐页查看。[阅读入口](docs/team_guide/README.md)、[PDF](output/pdf/AIAA3201_Project3_Teammate_Guide_zh.pdf)、[本轮日志](worklogs/2026-11-16-teammate-guide.md)。没有新科研实验，T04停点保持。

## 2026-11-16 · 署名、多图PPT与共享数据用途

按用户反馈生成10页署名修订版，图片对象9增至18，增加双目/NYU画廊、重排讲稿与第7页电影；逐页渲染及PowerPoint变动页/播放检查完成。核对用户指明的本地project3_depth：核心数据已用于Part1/2，额外BMX/tennis只有RGB和二值mask，非第二套监督深度训练集；记录旧NYU/redownload哈希差异和以后数据量对照条件。没有训练/新推理，T04停点不变。[PPT](reports/midterm_video/PPT_VISUAL_REVISION.md)、[数据判断](reports/midterm_video/DATASET_SCOPE_REVIEW.md)、[本轮日志](worklogs/2026-11-16-midterm-visual-revision.md)。

## 2026-11-17 · 中期PPT逻辑、局限与未来方向

按用户反馈将NYU结果/案例/诊断连贯呈现，视频作为并列问题，新增独立局限页和未来验证页；10页计划4:40，最后75秒专讲结尾。最终v5全页渲染与PowerPoint结尾/电影播放已检查；保留署名、真实图像和冻结实验，未启动任何改进。[交付](reports/midterm_video/PPT_NARRATIVE.md)、[本轮日志](worklogs/2026-11-17-midterm-narrative.md)。尚无录音/成片/Canvas提交，T04停点保持。

## 2026-11-17 · 中期PPT评论小修

按用户提供的v4评论补齐v5未覆盖细节，交付独立v6：原理/真实左右输入、UniDepthV2深度后处理对象/输入/评价、诊断主结论、指标方向/解释、黄色裁剪框及视频提示。10页计划4:40，方法40秒，最后75秒不变；新讲稿573词。全页渲染、原生重点页与顺序进入视频正常/慢放已验，无新实验。[交付](reports/midterm_video/PPT_REVIEW_FIXES.md)、[本轮日志](worklogs/2026-11-17-midterm-review-fixes.md)。

## 2026-11-17 · 中期答辩问题与参考回答

复核第6版讲稿、冻结协议和诊断证据，整理16个中英问题、可练习英文回答及追问边界，涵盖贡献、方法选择、诊断/未来改进、视频/评价公平性、跨组校准对照与应用。[问答](reports/midterm_video/MIDTERM_QA.md)、[本轮日志](worklogs/2026-11-17-midterm-qa.md)。仅答辩准备，无新实验，不改PPT或冻结结果。

## 2026-11-19 · 恢复 Part 3，边缘感知细化初试

用本机现有原位 CPU 环境及冻结 dev795，完成一个定参亮度引导实验，并以同配置无引导平滑作机制对照。全图 AbsRel 0.117945 → 0.117835，跳变带 0.145988 → 0.145306；带外微增，未通过验收，不进入测试。[结果](results/part3-improvement/dev795_edge_pilot_20261119/README.md)、[工作记录](worklogs/2026-11-19-part3-edge-pilot.md)。

## 2026-11-19 · 主分支汇总

按用户明确要求更新main，先获取最新远端并保留PR #12已合入docs/midterm-qa的4451bce。确认当时13个远端分支头均为其祖先，main从9d34940快进到完整开发历史，另补入口与分支收敛约定。七项CPU检查通过，冻结脚本/历史证据保留；Part3失败初试不升级为已冻结方法。[本轮记录](worklogs/2026-11-19-main-sync.md)。只汇总既有内容，无新科研实验，未批量删除旧分支。

## 2026-11-20 · Direction C 局部细化、消融与冻结测试

用户确认 Direction C。用既有预测做三档跳变阈值的 dev795 对照，先冻结 0.05 m 再跑完整 test654。测试全图 AbsRel 降 0.075%，带内降 0.425%，带外增 0.00001078。未重训、重跑基线模型或回调参数。[测试报告](results/part3-improvement/test654_local_edge_20261120/README.md)、[复现及交接](worklogs/2026-11-20-part3-local-edge.md)。

## 2026-11-20 · 同焦点背景虚化对照

固定 RGB、焦平面和虚化参数，渲染 #1426、#0722、#0458 的原始与细化深度效果。12 张 PNG 及差值复核通过；局部轮廓有变化，整图接近，细叶和玻璃附近混色仍在。[结果](results/application/background_blur_20261120/README.md)、[复现记录](worklogs/2026-11-20-background-blur.md)。

## 下一步

1. 帧数规则已澄清，当前正式70帧；中期视频要求/截止由用户提供，最终Canvas版本/最终截止仍待核对。
2. T03两模型正式70帧/双端审计/并排及AI静态检查完成，一名用户的主观视频反馈已记录；据此整理报告图注，保留原位环境，不重跑两方法。
3. T05 及 T06 已完成测试和应用对照；将冻结指标、边界收益与应用困难例写入报告。测试后不修改方法参数。
4. 两人确认最终分工及提交要求；最终报告、打包和提交待完成。

后续工作在此添加日期和session log链接，不重写历史证据。每项完成必须有实际产物或明确的运行日志。
