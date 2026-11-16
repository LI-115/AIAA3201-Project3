# 共享下载包是否用于Part3 · 2026-11-16

**结论：本地`project3_depth`是本项目的共享材料包，核心数据已经用于Part1/2；其中新增可见的动态序列可以作为后续可选展示/诊断素材，但不构成第二个带深度GT的监督训练集，也没有证据表明专门限定Part3。当前中期不新增训练。**

## 依据与来源范围

用户本轮明确说明所指素材来自老师公告：共享GPU服务器按project1/2/3/4及checkpoints组织课程数据，已下载为`project3_depth`。该公告说明了存放方式，没有声明“Part3专用”或要求训练。原公告由用户转述，本轮未独立登录服务器或Canvas；实际文件核验针对本地下载副本。

本地课程说明PDF，SHA `ea65076917e87febb0c3c67773b9fc6edf304e2821a74266a03f22ef33abc226`：第2页Dataset Scope列明Middlebury、NYU和指定视频，并说明无需额外数据集；第4页§5.3要求一个轻量改进，§6.1列下载和官方795/654划分。已提取完整相关文字并查看第2/4页渲染。该现存PDF封面写Spring2027，不能据此推断未见的最新Canvas版本；70帧规则仍依用户已转述的教师澄清。

## 实查内容与建议用途

| 包内内容 | 本轮证据 | 当前/后续用途 |
|---|---|---|
| `MiddEval3/trainingQ` | 15场景、15左图和15左视差GT | 已用于Part1-A，不是新数据；SGBM本身没有神经网络训练 |
| `MiddEval3/testQ` | 15场景，有RGB/标定，无`disp0GT.pfm` | 课程不要求该benchmark test；不是带GT的新增训练集 |
| `nyu_depth_v2_labeled.mat` | 与已验证好文件SHA不同；此前旧包曾读取失败 | 保留历史文件，不用于新运行；本轮未再全量解码该旧副本 |
| `redownload/nyu_depth_v2_labeled_redownload.mat` | SHA匹配冻结好文件，2,972,037,809字节 | 已用于Part2-A的1449张图；795开发/654测试，不是额外数据 |
| `splits.mat` | SHA匹配原固定划分 | 继续沿用，不重划或把test纳入开发 |
| `davis_rollercoaster.mp4` | SHA匹配正式源文件 | 已用于Part1-B/2-B，70真实帧 |
| `dynamic_clips/bmx-trees`及mask | 80 RGB +80 mask，全部mask取值0/255，文件名对应 | 可选视频一致性/前景区域或应用案例，无米制深度GT |
| `dynamic_clips/tennis`及mask | 70 RGB +70 mask，全部mask取值0/255，文件名对应 | 同上，不能把mask的0/255当深度值 |

完整SHA/计数与本轮范围见[精简审计](shared_download_audit_20261116.json)。两段动态序列的所有RGB文件SHA与11月5日已保全审计匹配；本轮重新统计全部mask像素值。本轮没有对视频重新推理，没有将可选片段混入正式70帧。未发现这两个序列目录中的深度数组文件。

课程包与网站可下载内容的范围需要区分。[NYU官方数据页](https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html)另外提供raw序列，但labeled数据是raw的子集，raw需要时间同步和RGB坐标对齐；本地这个包没有因包含labeled就自动获得另一套独立训练数据。不能直接下载raw邻帧并当作与test654无关的新训练集。[Middlebury官方数据页](https://vision.middlebury.edu/stereo/data/)说明其任务资产是双目图和视差图；“trainingQ”是数据分区名称，不表示我们已训练模型。

## 是否做“不同训练集比较”

当前包不支持一个公平的“NYU深度监督训练 vs BMX/tennis深度监督训练”实验，因为后两者只有RGB/二值mask，没有相同的深度目标。用基础模型给它们生成伪标签会成为另一种自训练方案，改变了问题和验证要求，不能当作已有GT或直接作为中期已完成工作。

目前更合适的取舍：中期继续呈现基线与诊断；以后若选择视频/背景虚化方向，这两段可做额外定性案例，逐段单独记录输入、帧率来源、固定色图与选择规则。它们不能替代课程指定片段，也不能提供米制精度结论。若使用掩码辅助处理，需说明来自人工标注，避免把额外输入的效果全部归因于深度模型。

如果后续确实要研究训练数据的影响，可以先用dev795设计**数据量/子集对照**，而不是虚构第二套深度训练集：

1. 在dev795内先固定训练/验证划分，尽可能按场景隔离；固定待训练的轻量组件、初始化、损失、输入尺寸和训练预算。
2. 比较同域训练子集的不同数量或组成，使用同一验证集。明确这是“数据量/组成”实验，不称为“跨数据集”比较；区分固定更新步数与固定epoch的预算含义。
3. 保留冻结UniDepth基线。全部方案/参数冻结后，才在完整test654做一次最终评价；不得用test结果反向选方案。
4. 如改成引入真正外部深度数据，需另核对GT单位/对齐/许可、与NYU测试场景的重叠、预训练污染及可比训练预算。资源协调和训练入口可行性也尚未验证。

以上是后续可行性分析，不是已选定研究方向或已获独占GPU；当前局部边界候选也仍是假设。本轮没有训练、拟合、搜索、消融或新增test654评价。

## 复核命令

新增[audit_shared_download.py](audit_shared_download.py)只读文件、SHA和像素值；`--prior-audit`指保全的11月5日原审计，机器实际位置保留在LOCAL_CONTEXT。输入包和原课程PDF不再分发进Git。

```bash
envs/video/bin/python reports/midterm_video/audit_shared_download.py \
  --input "$SHARED_DOWNLOAD" --prior-audit "$LEGACY_DATA_AUDIT" \
  --course-pdf "$COURSE_PDF" --output "$NEW_AUDIT_JSON"
```
