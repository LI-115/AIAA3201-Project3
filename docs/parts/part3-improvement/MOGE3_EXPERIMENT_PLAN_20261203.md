# Part 3 后续实验设计 · MoGe-3 的逐图早停

2026-12-03，Asia/Shanghai。研究对象是单张 RGB 的米制深度。待检验的问题是，在同一组预训练权重下，第一步细化提供的信息能否帮助我们把后两步计算分给受益更多的图像？本期产物是实验设计和开发集划分。模型适配、速度和质量均待实测。

## 为什么选择这个基线

- 课程基线 UniDepthV2 ViT-S 已在完整 NYU 开发集上独立复算，AbsRel 为 0.117945。已有 Direction C 在冻结后的测试集上使全图 AbsRel 相对下降约 0.075%，带外略升。此前开发诊断中，深度跳变带占约 15% 有效像素，贡献约 20% 的现有误差。新实验同时观察边界和整图，且复用已有原始预测。[开发诊断](../../../results/part3-diagnostics/README.md) · [冻结实验](../../../results/part3-improvement/test654_local_edge_20261120/README.md)
- 选用 MoGe-3 ViT-L 作为改进对象。它把初始几何预测转换到三维空间，再逐步更新。官方接口默认细化三步，同一组权重也支持固定零步或一步。论文表 C.1 的 NYU 米制深度 Rel 在零步和三步时分别为 7.10% 和 8.43%，同表 MoGe-2 为 6.90%。表 C.3 中边界 F1 的收益来自其他四个数据集。NYU 上是否值得多算、哪些图受益，都有待用课程协议实测。[论文附录 C](https://arxiv.org/html/2607.17967v2) · [推理接口](https://github.com/microsoft/MoGe/blob/main/moge/model/v3.py)
- 研究目标是找到更好的**误差与实际延迟的取舍**。如果课程协议下 MoGe-2 的全图误差最低，在横向表中按实报告。任何对“最强”的表述均写明比较范围、指标和协议。

## 一次只改一个因素

| 实验组 | 设置 | 回答的问题 |
|---|---|---|
| 课程参照 | 从 UniDepthV2 ViT-S 已存预测取相同样本 | 新方法在已有课程结果中处于什么位置？ |
| 外部强对照 | 官方 MoGe-2 ViT-L，固定 RGB 输入，无真实内参 | 换成另一套强权重，整图精度能到哪里？ |
| 主基线 | 官方 MoGe-3 ViT-L 固定三步 | 原模型按默认迭代次数的精度与耗时如何？ |
| 固定步数消融 | 同一 MoGe-3 权重分别固定零、一步和两步 | 统一减少步数是否已足够？零步也保留当前权重的初始预测。 |
| 提议方法 | MoGe-3 每张图先做一步，再决定停下或共做三步 | 第一次更新能否指导后续计算？ |
| 等预算随机对照 | 让相同数量的图像继续两步，图像均匀随机选择 | 收益来自“挑对图”还是来自平均少算？ |

MoGe-2 只做横向评价。它不参与选择门槛。同一模型各组统一输入预处理、分辨率、精度、米制恢复和评价区域。[MoGe-2 权重](https://huggingface.co/Ruicheng/moge-2-vitl) · [MoGe-3 权重](https://huggingface.co/Ruicheng/moge-3-vitl/tree/main)

MoGe-3 的作者权重仓库 revision 为 `184008f877d7ad1ad4c2cd2182a9bd1f63d0e5be`，公示的 `model.pt` 文件 SHA-256 为 `9b41b7b9f65ad80aab7ad686f5e9cc0d1fd33f1964022618dfbcd52fc1fb7925`。这里只登记下载时须匹配的预期值。[权重版本](https://huggingface.co/Ruicheng/moge-3-vitl/commit/184008f877d7ad1ad4c2cd2182a9bd1f63d0e5be) · [文件校验值](https://huggingface.co/Ruicheng/moge-3-vitl/blob/main/model.pt)

## 数据与早停规则

- 使用课程 NYU dev795，按真实拍摄场景字段 `scenes` 整组分配。同一场景编号下的多张图只进入一侧。调规则用 623 张、200 个场景，最后确认用 172 张、49 个场景。20 张接口验证图各取自不同的调参场景，计入 623 张。列表使用 NYU 原始 1-based ID，读取 HDF5 时减一。[固定名单和生成规则](../../../assets/diagnostics/moge3_dev_scene_split_20261203.json)
- 第一版只用一个分数。记录细化器原生网格上第一步前后的 log-z 差值 Δ，减去该图的中位数，再取绝对值的第 90 百分位。整张图近似一致的移动对该分数影响较小。高分代表局部更新幅度较大，可能值得继续。这个假设只在调参集检验。内部 log-z 位于米制恢复之前，不能当作米制误差或置信度。[模型更新和逐步米制恢复](https://github.com/microsoft/MoGe/blob/main/moge/model/v3.py)
- 候选门槛预定为 623 张分数的第 25、50、75 百分位。分数高于门槛时继续两步，其他图停在第一步。规则不读取 GT、场景标签或后续步数的结果。使用同一次前向传播的编码特征，在细化循环里真正停止，只对选中的最终步运行官方米制解码。开发诊断可另用逐步导出模式保存各步预测。
- 课程评价使用原始 480×640 RGB、filled depths（米）、裁剪 `[45:471,41:601]`、有效 GT `[0.001,10]`。完整预测检查有限值后裁剪，逐图度量后等权平均，无 GT 尺度对齐。模型自行估计相机参数，MoGe-3 设 `fov_x=None`、`apply_mask=False` 取稠密深度，保留模型内部用于恢复焦距与偏移的机制。评价掩码仅取决于课程协议。沿用已有 GT 相邻深度差 ≥0.10 m、膨胀半径 3 px 的跳变带，分别计算带内和带外 AbsRel。该指标衡量跳变附近的米制误差。[NYU 协议](../part2a-nyu/README.md) · [跳变带定义](../../../results/part3-diagnostics/README.md)

## 执行顺序与停止条件

1. **20 张接口验证。** 在协调好的 Linux GPU 上新建独立环境，先用名单第一张做安装和推理验证，成功后扩至 20 张。记录源码 commit、两套权重各自的 revision 和文件 SHA-256、PyTorch/CUDA/FlexGEMM/Triton、驱动、实际 token 数和精度。MoGe-3 从官方分辨率等级 9、batch 1 开始，同组使用相同精度；如需调整才能运行，整组重新建立对照。检查整张米制输出形状和有限性，对比逐步导出与单独固定步数的结果。两个强制分支分别对照官方一步、三步，记录逐图最大绝对差及各指标差，并用重复官方运行估算数值波动。若等价性或原始稠密输出无法通过，先修复适配。测量真实固定步数的延迟差，若连免去后两步都没有可重复的速度空间，停止这项早停设计。[官方环境说明](https://github.com/microsoft/MoGe#installation)
2. **623 张验证研究假设、选择一个阈值。** 记录每张图第一步的分数、各步全图及跳变带误差。对三个候选预算，计算在相同续算图数下，随机分配的期望误差，以及假设已知 GT、按“一步误差减三步误差”最大的图优先续算所得的带内误差下界，同时列出该分配的全图误差。比较分数与实际收益的排序。候选规则须满足相对固定三步的整图与带内 AbsRel 均不恶化超过 1%，且带内误差优于等预算随机期望。符合条件的阈值中取续算图数最少者，并列取整图误差较低者，再并列取较高阈值。若没有符合条件的阈值，保留固定步数结果，结束本轮。1% 是本方案提出的相对误差容忍度。
3. **172 张整组留出确认。** 在查看这些图的误差前登记阈值、代码、模型、计时设置与哈希，只运行一次完整确认。表中给出全图 AbsRel、RMSE、δ1、带内及带外 AbsRel、平均实际延迟、P50/P95、峰值显存和续算比例。画延迟–AbsRel 散点图及同预算随机对照；对误差差值报告按场景配对重采样的 95% 区间（2,000 次，重采样后仍逐图等权，随机对照按该次样本的续算比例重算）。预设通过条件是比固定三步的平均延迟至少缩短 10%，整图和带内 AbsRel 均不恶化超过 1%，并且带内优于等预算随机期望。任何一样快或更快的固定步数组若在整图和带内均不差，优先选择固定组。报告随机差值的置信区间；跨零时将挑图收益标为不确定，暂缓测试。
4. **冻结与最终评价。** 只有确认支持这项改动，才冻结最终配置、源代码及权重哈希，并将预定方法和对照一起在 test654 评价一次。既有课程基线和 Direction C 过去已评价过该测试集，论文中说明这段历史。此次方法选择及阈值仅取自开发数据。若确认失败，保留负结果和既有 Part 3，结束本轮，后续如有新假设另立实验。

## 怎样测速度和报告证据

- 使用同一张 GPU、相同分辨率和 batch 1，在已协调的时段记录后台负载。各模式先预热 10 张，随后对相同图像交错测量 3 轮，轮换运行顺序，每图先取 3 轮均值。以已解码的内存 RGB 为起点，计入预处理、数据传输、首次编码、打分与分支、实际执行的细化步及最终米制深度回传。计时边界同步 CUDA，排除模型加载、文件读写和指标计算。保存所有原始时延；共享负载使结果无法复现时单列质量结果，另约时段验证速度。
- 随机对照的质量期望可用已缓存的一步、三步预测精确计算。设续算比例为 p，每幅图权重为 (1-p) 与 p，再求逐图均值。匹配续算图数保证平均步数相同，各幅图实际耗时会变化。主要速度结论只使用真实在线分支实测。
- 后续结果另建运行目录。保存逐图 ID、分数、执行步数、评价值、时延、失败记录、汇总和复核命令。完整浮点预测留在忽略目录。可视化同时展示固定一步已经足够的图，以及多两步确有改善或反而变差的图。案例从调参集按逐图带内收益的第 10、50、90 百分位各选最近一张，并列按 ID 取小。各图使用相同深度、误差色标。优先交付固定步数表；在有证据支持前，报告仍引用已完成的 Direction C。

## 首轮执行入口（2026-12-10）

[环境安装](../../../scripts/setup_moge3_smoke.sh)固定 MoGe 源码提交 `74fbce054ebed49800de42d0ad0e83495065719a`，下载并核验上述权重。运行环境需要 Linux、CUDA GPU、Git 和 uv。安装目录使用一个新路径，课程服务器驱动 570.211.01 使用固定的 CUDA 12.8 PyTorch wheel，可以用 `MOGE3_PYTHON` 指定现有 Python 3.12 解释器。安装完保存依赖版本。服务器无法访问权重站时，可把已下载的官方权重通过 `MOGE3_CHECKPOINT` 交给安装脚本核验。

以下命令在课程仓库根目录执行，其中 `MOGE3_RUNTIME`、`NYU_DATA`、`NYU_SPLITS` 填为对应资源路径。

```bash
bash scripts/setup_moge3_smoke.sh "$MOGE3_RUNTIME"
"$MOGE3_RUNTIME/.venv/bin/python" scripts/moge3_nyu_smoke.py \
  --data "$NYU_DATA" --splits "$NYU_SPLITS" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json \
  --source "$MOGE3_RUNTIME/source" --checkpoint "$MOGE3_RUNTIME/weights/model.pt" \
  --count 1 --output outputs/moge3_fixed_smoke1_20261210
```

[固定步数验证脚本](../../../scripts/moge3_nyu_smoke.py)默认用 FP32。从一张扩至 20 张时另设输出目录，并将 `--count` 设为 20。每张图分别记录一步及三步耗时和课程误差，完整浮点输出位于运行目录。脚本用 `atol=1e-4 m`、`rtol=1e-4` 初步检查固定步数重复推理与逐步导出的结果一致性。单张运行只用于接口检查。只有独立计时和逐步对照通过后再验证早停分支。

[2026-12-10 波动定位及 20 图实测](../../../results/part3-improvement/moge3_smoke20_20261210/README.md)已经归档。初步观察支持固定一步作为效率对照。三步局部像素波动已复现，后续评价将同时报告数值波动与逐图指标差异，保持已登记的像素容差供对照。

## 623 张拟合集执行入口

[收集脚本](../../../scripts/moge3_fit_scores.py)在官方固定一步的第一次细化中读取原生 log-z 更新量。最终评价使用这次固定一步的官方米制输出，以及另一次独立的固定三步推理。逐图保存分数、全图及区域误差。输出按 ID 原子写入，同一代码、数据和环境下可以续跑。此阶段使用 FP32、分辨率级别 9，沿用 20 图的 FlexGEMM 设置。

```bash
export FLEX_GEMM_AUTOTUNE_MODE=never
export FLEX_GEMM_USE_AUTOTUNE_CACHE=0
export FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE=0
flock -n "${MOGE3_RUN}.lock" python3 scripts/moge3_fit_scores.py \
  --data "$NYU_DATA" --splits "$NYU_SPLITS" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json \
  --source "$MOGE3_SOURCE" --checkpoint "$MOGE3_WEIGHTS" --output "$MOGE3_RUN"
python3 scripts/analyze_moge3_fit_scores.py \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json \
  --run "$MOGE3_RUN" --output "$MOGE3_ANALYSIS"
```

[分析脚本](../../../scripts/analyze_moge3_fit_scores.py)要求完整的 623 张覆盖。它报告分数与三步收益的 Spearman 相关、区分收益正负的 AUC，以及三个预定分位点下的同预算随机和按真实收益排序的参考。阈值是否符合拟合集规则与固定一步是否同时更省计算、误差更低，分别在摘要中登记。本阶段耗时无效用于评价早停速度，因为分数采集和固定步数预测是分开执行的。

## 同图模型对照

[同图对照入口](../../../scripts/compare_nyu_fit623_baselines.py)只匹配预登记的 623 个官方图像 ID。UniDepthV2 全图指标从冻结开发表提取，带内和带外指标从已复核的开发诊断逐图表提取。MoGe-3 使用固定一步。MoGe-2 则由[独立运行入口](../../../scripts/moge2_fit623.py)读取已核验的作者权重，FP32、分辨率等级 9、RGB-only 自估焦距。运行配置和输出哈希随逐图结果登记。留出确认集与测试集不参与本对照。

## 单调米制校准的拟合集实验

[固定一步误差诊断](../../../results/part3-improvement/moge3_fixed1_residuals_20261210/README.md)提出深度范围校准。比较固定一步原始输出、全局单倍率和两参数单调幂律。按照场景分组复用既有固定五折的划分，每张图只按所在折的训练参数生成折外结果。临时拟合数据每图在有效 GT 支持内等间距取至多 4,096 个像素，每图等权。令 `d` 为裁剪到 [0.001,10] 米的原始预测，幂律为 `a × (d / 1 m)^b × 1 m`，输出再按课程范围裁剪。拟合目标为采样 AbsRel；参数范围取 `a∈[0.5,2]`、`b∈[0.5,1.5]`，单倍率固定 `b=1`。这两个区间仅为本实验的预设取值范围。

评价用全部有效像素，按图等权汇总。报告全图、带外、边界带 AbsRel 和五折详情，并用 2,000 次按场景配对重采样描述差异。候选须在全图和带外优于原始输出，且边界带 AbsRel 不高于原始。两参数还须在全图和带外优于单倍率。真实数据拟合和指标以落盘结果为准，确认集和测试集保持留出。

```bash
export FLEX_GEMM_AUTOTUNE_MODE=never
export FLEX_GEMM_USE_AUTOTUNE_CACHE=0
export FLEX_GEMM_AUTOSAVE_AUTOTUNE_CACHE=0
flock -n "${MOGE3_FLOAT_RUN}.lock" python3 scripts/export_moge3_fixed1_fit623.py \
  --data "$NYU_DATA" --splits "$NYU_SPLITS" --manifest "$FIT_MANIFEST" \
  --source "$MOGE3_SOURCE" --checkpoint "$MOGE3_WEIGHTS" --output "$MOGE3_FLOAT_RUN"
python3 scripts/calibrate_moge3_fixed1_fit623.py --data "$NYU_DATA" \
  --manifest "$FIT_MANIFEST" --run "$MOGE3_FLOAT_RUN" --output "$CALIBRATION_RESULTS"
```

导出保存未经评价裁剪的完整 FP32 米制数组，每图另登记 SHA-256。校准读取哈希一致且覆盖整个拟合集的导出目录，并独立复算原始输出的逐图指标。数据和运行根目录见本机上下文。
