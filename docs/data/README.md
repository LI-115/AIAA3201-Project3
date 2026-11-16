# 数据、模型资产与评价输入

数据全集、模型权重和原始浮点输出不进入 Git。官方链接集中在 [course_sources.json](../../assets/course_sources.json)，原始小型核验记录在 [assets](../../assets/README.md)。本项目不使用视频分割掩码作为深度真值。

## Middlebury trainingQ

课程简称 trainQ，官方目录实际为 `trainingQ`。15 场景，每场景需要 `im0.png`、`im1.png`、`calib.txt`、`disp0GT.pfm`。在根目录执行：

```bash
python scripts/prepare_middlebury.py
```

脚本从 Middlebury 官方地址下载两份压缩包，校验后只提取 trainingQ：

| 文件 | SHA-256 |
|---|---|
| MiddEval3-data-Q.zip | `a1411f283b523541e0d2e8b3a1dd6618974a0e539aea0122490791a041fffc09` |
| MiddEval3-GT0-Q.zip | `489b6a4015951a3c865aa54c0f37dcb648b5d0efad8019264e22499cef35ca45` |

结果为 `data/middlebury/trainingQ/<scene>/`，下载清单为 `data/middlebury/downloads.json`。PFM 头部 scale 符号表示字节序；不能把绝对值再乘到真值上，读取后须翻转行序。标定使用 quarter-resolution 文件，baseline 为 mm。

## NYU Depth V2 labeled

[官方数据页](https://cs.nyu.edu/~fergus/datasets/nyu_depth_v2.html)；[labeled MAT](https://horatio.cs.nyu.edu/mit/silberman/nyu_depth_v2/nyu_depth_v2_labeled.mat)；[官方 splits](https://horatio.cs.nyu.edu/mit/silberman/indoor_seg_sup/splits.mat)。浏览器下载到本地后可以 scp 上传；网页无响应时用 curl 跟随重定向并检查文件，而不是更换成不明预处理版。文件名有 `redownload` 仅用于区分之前损坏副本。

| 本项目路径 | 大小 / SHA-256 |
|---|---|
| data/nyu/nyu_depth_v2_labeled_redownload.mat | 2,972,037,809 字节；`2d724b0c0ab358aa1ce5df855e5bd14a2279ab7202efe22f32a30d612dcb86aa` |
| data/nyu/splits.mat | `6e081404491a8bfba2f066beaa9713ef6046f9007aa5f799f2a350506a580cee` |

MAT 是 HDF5 格式，使用 h5py；splits 使用 scipy.io.loadmat。不能依靠改阅读库修复压缩块损坏；当前重下载副本已全量读取 1,449 样本，通过核验。

| HDF5 字段 | 存储形状 | 每样本转换 | 语义 |
|---|---|---|---|
| images | (1449, 3, 640, 480) | `images[i].transpose(2,1,0)` | uint8 RGB，480×640×3 |
| depths | (1449, 640, 480) | `depths[i].T` | filled depth，米 |

使用官方划分：`trainNdxs` 795 张作为开发集，`testNdxs` 654 张作为测试集；MATLAB 编号减一才能访问数组。两集合无交集且合计 1,449。不要从所有图随机重新划分，也不要误用 rawDepths 或 labels。

评价统一使用 Python crop `[45:471, 41:601]`、GT 闭区间 `[0.001,10] m`、预测裁剪至同区间，非有限预测显式报错。模型 RGB-only 推理，不提供真实相机内参、不以 GT 做尺度对齐。每图算 AbsRel / RMSE / δ1 后等权平均。协议实现见 [nyu_protocol.py](../../scripts/nyu_protocol.py)。

## 视频：按老师澄清使用min(源帧数,100)，当前70帧

官方 `davis_rollercoaster.mp4` 完整文件为 70 帧、960×540、24 FPS、1,809,560 字节，SHA-256：

`7268cbecd9806a1e90a416de50dc02e50b4ae01428d5971837cf679dd0c87cb8`

已通过 OpenCV、FFmpeg 和 DAVIS 官方清单核查，见 [证据报告](../../reports/VIDEO_100_FRAME_CHECK.md)。其他已检查输入 bmx-trees 为 80 帧、tennis 为 70 帧；0/255 PNG 是掩码，不能用于米制深度评价。

2026-11-11用户转述老师澄清：超过100帧用100，不足则用全部原始帧。正式选择前min(N,100)，本片用全部70帧；[规则来源](../../assets/video/course_protocol_20261111.json)标明用户转述，未独立查看教师原文。素材数量不再阻塞。仍不重复/插值、不拼不同场景、不静默替换。

[共享输入准备](../../results/video-inputs/README.md)已完整扫描70帧并保存70张无损PNG，记录源/PNG/RGB hash。两个新入口只读取同一PNG目录，强制相同manifest及固定模型资产hash；保留旧固定路径脚本不改。实际命令和GPU待办见 [统一运行说明](../parts/video-comparison.md)。

## 原始预测与 Git 导出

UniDepth 完整输出 `pred_depths.npy` 是未裁剪的 float32 米制深度。dev 文件 976,896,128 字节，test 文件 803,635,328 字节；本仓库只存汇总、逐图指标、审计和少量预览。后续诊断需要向项目成员取得完整开发预测和数据，保存在忽略目录；不能从彩色预览反推深度。

模型版本、下载和哈希见 [assets README](../../assets/README.md)。来源和使用条件见 [第三方说明](../../THIRD_PARTY_NOTICES.md)。

## 教师共享project3_depth包（2026-11-16核查）

公告由用户转述，指按项目组织的共享材料，并非独立Part3训练集。已检查本地下载副本，核心6文件SHA、trainingQ/testQ、BMX80/tennis70 RGB及mask全部归档；额外mask为0/255前景掩码，无米制深度GT。根目录旧NYU与好文件不匹配，继续用redownload匹配副本。[完整用途判断及后续训练比较条件](../../reports/midterm_video/DATASET_SCOPE_REVIEW.md)。
