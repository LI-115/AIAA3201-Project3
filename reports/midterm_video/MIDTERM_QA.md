# 中期展示答辩准备 · 对应第6版

2026-11-17，按当前已核验基线与dev795诊断整理。中期完成到诊断；改进、消融、新测试评价和应用均未实施。以下英文是可练习的回答，不代表已发生的现场答辩；建议先练Q1、Q3、Q4、Q6、Q8和Q13。原PPT及讲稿不改动。

## Q1 使用预训练模型，你们自己的工作是什么？

**English question:** What is your own contribution beyond using pretrained models?

**中文要点：** 贡献在可靠实现、输入/结果核验和诊断；目前没有新网络或已验证改进，不把使用官方权重说成训练。

**Suggested answer:** We use official pretrained models without retraining. Our work includes the stereo pipeline, reproducible evaluation, identical video inputs, output verification and development-set error diagnosis. We independently recomputed the NYU metrics from the full floating-point predictions. At this checkpoint, our contribution is a verified experimental pipeline and evidence for the next study. We have not yet demonstrated a new algorithm or improvement gain.

证据：[总状态](../../STATUS.md)、[NYU核验](../../results/part2a-nyu/README.md)、[诊断](../../results/part3-diagnostics/README.md)。

## Q2 为什么选这四个方法？能直接比较它们谁最好吗？

**English question:** Why did you choose these four methods, and can their scores be compared directly?

**中文要点：** 分别回答双目几何、单图米制精度和视频稳定性问题；不是四模型同一排行榜，不声称穷尽模型选择。

**Suggested answer:** StereoSGBM provides a geometric baseline using two views. UniDepthV2 predicts metric depth from one RGB image. DAV2 and VDA let us compare independent frame predictions with joint processing over time. They address different parts of the project, so their scores do not form one ranking. We compare methods only within compatible inputs, outputs and evaluation protocols.

证据：[第6版讲稿](NARRATION_REVIEW_EN.md)、[双目](../../docs/parts/part1a-stereo/README.md)、[单目](../../docs/parts/part2a-nyu/README.md)。

## Q3 边界只贡献约20%的误差，为什么优先改边界？

**English question:** Why focus on boundaries if they account for only about 20% of the current AbsRel?

**中文要点：** 局部误差更高，所以适合作为一个范围明确的待验证假设；大部分误差仍在带外，不保证整体大幅提升。

**Suggested answer:** The boundary band has higher local error, so it gives us a focused hypothesis to test. However, it contributes only about 20% of the existing image-equal AbsRel. We do not claim that boundaries explain most errors or that refinement will produce a large overall gain. We will check whether local benefits also improve whole-image performance without harming other regions.

追问提示：20%是现有AbsRel的区域分解，不是“预期提升20%”，也不是RMSE或所有误差的占比。区域深度/内容与filled GT可能混杂，统计不建立因果。

证据：[区域统计](../../results/part3-diagnostics/dev795_20261115/regions.csv)、[解释范围](../../results/part3-diagnostics/dev795_20261115/analysis_notes.json)。

## Q4 具体准备改什么？算法已经实现了吗？

**English question:** What exactly will you improve, and have you implemented the method yet?

**中文要点：** 对UniDepthV2已有深度做局部后处理，输入对应RGB和冻结深度；不是重训练或视频方法，尚未选定具体算法/参数。

**Suggested answer:** Our proposed target is UniDepthV2's existing depth prediction. We plan to use the corresponding RGB image to guide local depth post-processing. The idea is to investigate depth transitions while limiting changes elsewhere. The exact algorithm and parameters still need to be chosen on the development set. We have completed diagnosis, but have not implemented or evaluated the refinement yet.

证据：[未来工作约束](../../docs/parts/part3-improvement/README.md)、[第6版第10页内容](PPT_REVIEW_FIXES.md)。

## Q5 如何证明收益来自RGB引导，而不是普通平滑？

**English question:** How will you separate the benefit of RGB guidance from ordinary smoothing?

**中文要点：** 原预测、普通平滑、RGB引导细化；消融控制邻域及其他设置，检查纹理复制/光晕/细物体损失。验收阈值尚未冻结，不编造。

**Suggested answer:** We plan to compare the original predictions, ordinary smoothing and RGB-guided refinement on the same development images. An ablation will remove RGB guidance while keeping the remaining settings comparable. We will measure boundary, nonboundary and whole-image errors, together with added runtime and failure cases. A visually sharper map alone will not count as evidence of better depth accuracy.

证据：[未来对照与验收](../../docs/parts/part3-improvement/README.md)。

## Q6 你们怎么证明VDA比DAV2更好？

**English question:** What evidence supports your claim that VDA is better than DAV2?

**中文要点：** 将前提收窄到本片段的人类观感；没有米制GT、运动补偿指标或整体排名证据，也不能把更平稳当更准确。

**Suggested answer:** Our current claim is narrower: in this clip, human review found smoother changes from VDA, especially near overlapping objects. We have no depth ground truth for the video and have not measured motion-compensated temporal error. Therefore, we report a qualitative observation rather than proving that VDA is generally more accurate or better in every scene.

证据：[用户反馈及范围](../../results/video-comparison70/human_review_20261115.json)、[正式比较](../../results/video-comparison70/README.md)。

## Q7 视频对照公平吗？颜色或精度设置会不会影响结论？

**English question:** How did you control the video comparison, and what differences remain?

**中文要点：** 同70张无损PNG、顺序/尺寸和像素hash一致，input_size同为518；每方法整段固定色标，不能跨模型凭颜色值比距离；FP32/FP16不同，尤其不能做等精度速度排名。

**Suggested answer:** Both methods receive the same 70 PNG frames in the same order, with verified pixel hashes and the same input-size setting. Each method uses a fixed color mapping across the clip, avoiding artificial changes from per-frame normalization. Their relative-depth values are not directly comparable in meters. DAV2 uses FP32 while VDA uses FP16 autocast, so this is not an equal-precision benchmark and we avoid runtime or architecture rankings.

证据：[共享输入与执行口径](../../docs/parts/video-comparison.md)。

## Q8 已经看过test654结果，后面怎么避免测试集泄漏？

**English question:** Since you have already evaluated the test set, how will you avoid test-driven tuning?

**中文要点：** 基线在测试前已冻结；后续诊断/方法/参数只用dev795，未来改进先冻结再完整测试，不根据test回调；承认已知基线测试分数，不伪称从未接触。

**Suggested answer:** The baseline was frozen before its test evaluation. All subsequent diagnosis uses only the 795 development images. Method selection, parameter choices and ablations will also stay on development data. We will freeze the refinement before evaluating it on all 654 test images and will not adjust it in response to test results. The existing test score is a fixed baseline reference.

证据：[测试前冻结](../../results/part2a-nyu/pre_test_baseline_freeze.json)、[NYU协议](../../docs/parts/part2a-nyu/README.md)、[诊断计划](../../results/part3-diagnostics/dev795_20261115/diagnostic_plan.json)。

## Q9 AbsRel、RMSE、δ1分别表示什么？主要结果是什么？

**English question:** What do your three depth metrics measure, and what is your main baseline result?

**中文要点：** AbsRel为相对绝对误差，RMSE单位米且更强调大误差，δ1为预测/GT双向比例严格小于1.25的比例。先逐图计算再等权平均；测试约0.115/0.399m/89.23%。

**Suggested answer:** AbsRel measures absolute depth error relative to ground-truth depth. RMSE measures error in meters and is more sensitive to large errors. Delta one is the fraction of valid pixels whose prediction-to-ground-truth ratio, in either direction, is below 1.25. Our frozen test baseline achieves about 0.115 AbsRel, 0.399 meters RMSE and 89.23% delta one. We compute each metric per image and then average equally.

公式：`AbsRel = mean(|prediction − GT| / GT)`；`RMSE = sqrt(mean((prediction − GT)^2))`；`δ1 = mean(max(prediction/GT, GT/prediction) < 1.25)`。每张图均只在协议有效区内计算，随后图像等权。

补充协议：filled depths（米），crop `[45:471,41:601]`；GT `[0.001,10]`，预测裁剪、非有限预测显式失败；无GT尺度对齐。黄色框表示评价crop。filled GT是固定评价参照，不代表每个案例均物理无误。

证据：[完整指标/协议](../../docs/parts/part2a-nyu/README.md)、[评价实现](../../scripts/nyu_protocol.py)。

## Q10 StereoSGBM只有约76%覆盖率，1.97px是否过于乐观？

**English question:** Does the stereo MAE look optimistic because invalid predictions are excluded?

**中文要点：** 确实是有效预测交集上的条件误差，故同时报coverage，不能称全图误差；两项都先逐场景算再等权平均。

**Suggested answer:** The MAE is conditional on pixels where both ground truth and prediction are valid. Missing predictions are not assigned zero error. That is why we also report coverage over all valid ground-truth pixels. Our scene-equal results are about 1.97 pixels MAE and 75.98% coverage. The error alone would give an incomplete picture of performance.

追问提示：约24%的未覆盖率是场景等权口径，不应当作整个数据集池化后的缺失比例。低纹理/遮挡是可能的失败情况，未做覆盖率缺失成因的全数据因果统计。

证据：[双目汇总与分母](../../results/part1a-stereo/summary.json)、[双目README](../../docs/parts/part1a-stereo/README.md)。

## Q11 你们怎么定义边界？这是物体边界吗？

**English question:** How do you define the boundary region, and is it a semantic object boundary?

**中文要点：** 有效GT四邻域差至少0.10m，标两端、7×7膨胀（半径3），限有效crop；是深度跳变代理，不是语义标签。GT只用于诊断/评价，不是后处理输入。

**Suggested answer:** We detect adjacent valid ground-truth pixels with a depth difference of at least 0.10 meters, mark both endpoints and expand the region by a three-pixel radius. This is a depth-discontinuity proxy, not a semantic object-boundary annotation. Ground truth is used for diagnosis and evaluation; the proposed refinement would receive RGB and predicted depth only.

证据：[预先固定定义](../../results/part3-diagnostics/dev795_20261115/diagnostic_plan.json)。

## Q12 例图是不是挑选出来的？如何代表整体结果？

**English question:** How were the visual examples selected, and are they representative of the dataset?

**中文要点：** 图像有意选典型差异，不是随机代表总体；结果前固定选择规则，取best/nearest median/three worst/max boundary gap，完整795统计支撑总体结论。

**Suggested answer:** We fixed the selection rules before computing the diagnostic results: the lowest error, the case nearest the median, the three highest errors and the largest boundary error gap. These are selected development cases, not a random sample or a separate estimate of average performance. Overall conclusions come from the full development statistics, while the examples illustrate particular failures.

证据：[计划](../../results/part3-diagnostics/dev795_20261115/diagnostic_plan.json)、[六例及选取理由](../../results/part3-diagnostics/dev795_20261115/cases.json)。

## Q13 其他组做了尺度校准、AbsRel更低，你们为什么不这样做？

**English question:** Why not use global scale calibration, and how would you interpret another group's lower AbsRel?

**中文要点：** 开发集拟合后冻结的全局校正可以作为另一个受控方法；不能用test GT逐图对齐，也不因看到其他组分数改变当前结果或宣称谁更好。不同版本/输入/协议/精度等都可能影响，不将差异单独归因FP16。

**Suggested answer:** A global scale fitted on development data and frozen before testing is a valid candidate for a separate controlled study. Our current baseline uses no ground-truth scale alignment, and we have not evaluated scale calibration. A lower score from another setup does not by itself establish a better method. We would first align model versions, preprocessing and evaluation, then distinguish the raw baseline from any calibrated variant.

追问提示：本组目前只提出局部细化假设，没有证明它优于全局校准；不要说“尺度校准一定作弊”，也不要把对方结果写成本组结果或新增实验。

证据：[当前原始基线](../../docs/parts/part2a-nyu/README.md)、[未来可行研究与约束](../../docs/parts/part3-improvement/README.md)。

## Q14 为什么是70帧，不是100？慢放是不是补帧？

**English question:** Why do you use 70 frames instead of 100, and does slow playback add inputs?

**中文要点：** 官方片只有70帧；老师澄清不足100用全部，来源为用户转述。慢放仅演示同一段，不新增输入；模型内部窗口padding也不计新源帧。

**Suggested answer:** The supplied clip contains 70 real frames. Under the clarified course rule, a shorter clip uses all available frames. Both models process those same 70 inputs. Quarter-speed playback only repeats the presentation of the existing sequence; it does not add experimental inputs or new predictions. Internal model padding is also separate from the number of real source frames.

证据：[规则来源及输入口径](../../docs/parts/video-comparison.md)、[用户转述澄清](../../assets/video/course_protocol_20261111.json)。

## Q15 额外BMX和tennis数据为何不用于深度训练？

**English question:** Why not train or evaluate depth accuracy on the extra BMX and tennis clips?

**中文要点：** 核查到RGB和二值mask，无米制深度GT；可定性视频/应用，不能直接监督深度或算米制精度。不是说永远不能用其他学习范式，而是本轮未设计/实施。

**Suggested answer:** The extra clips contain RGB frames and binary foreground masks, but no metric-depth ground truth. They can support later qualitative video or application tests. The masks cannot be treated as depth labels, so these clips are not directly usable as a second supervised metric-depth training set. We have not designed or run an alternative training approach at this checkpoint.

证据：[共享包核查](DATASET_SCOPE_REVIEW.md)。

## Q16 背景虚化如何证明改进有用？最大的风险是什么？

**English question:** How will the background-blur demo test practical value, and what failures do you expect?

**中文要点：** 固定焦点/虚化设置，比较原深度与细化深度；边缘光晕、纹理复制、薄物体损失均为待检风险，不预言结果。应用好看不能替代深度指标。

**Suggested answer:** We plan to render background blur using baseline and refined depth with identical focus and blur settings. This can reveal practical effects around foreground boundaries. We will look for halos, texture transfer and lost thin structures. The demo has not been implemented, and visual appeal will not replace quantitative depth evaluation. If refinement improves appearance but harms depth accuracy, we will report that trade-off.

证据：[应用计划](../../docs/parts/application/README.md)、[未来风险及对照](../../docs/parts/part3-improvement/README.md)。

## 现场回答底线

- 先回答已有证据，再说限制，最后一句说明如何验证；未做的用“we plan / have not yet”。
- 不说“VDA总体更准确”“边界是主要误差来源”“改进已经有效”“我们训练了新模型”。
- 不凭一个汇总分数跨组排名，不推测对方有泄漏或实现错误。
- 课上不确定的细节可以说：“We have not verified that yet. We would need a controlled experiment to answer it.”
- 这些内容不授权恢复T05/T06或重跑基线；PPT v6与原指标保持原样。
