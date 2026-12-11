# 2026-12-03 · MoGe-3 实验设计与开发集划分

- 执行者为 Codex。两位成员的人工复核待进行。
- 本次为 Part 3 后续方案设计，位于 `docs/final-report-draft`，开始时 HEAD 为 `6bfa2bc`。本次工作留在本地工作区。
- 日期为 2026-12-03，Asia/Shanghai。未记录精确起止时间。

## 目标和改动

为了检验强模型是否值得逐图分配计算，写入同一 MoGe-3 权重的固定步数、早停与随机对照，以及独立 MoGe-2 精度参照。明确筛选、留出确认和停止条件。生成固定的开发图名单，更新 Part 3 README、STATUS、AI_HANDOFF 和工作记录索引。[实验方案](../docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md) · [划分清单](../assets/diagnostics/moge3_dev_scene_split_20261203.json)

## 输入与关键命令

核对 MoGe-3 作者论文表 C.1、C.3、官方推理循环及公开权重页。所有外部数字保留作者协议。数据操作只读 `splits.mat` 的 `trainNdxs` 以及每个开发索引对应的 HDF5 场景元数据。按清单登记的盐值和排序规则生成分组。没有访问新方法的开发或测试预测，也没有运行 GPU。[论文](https://arxiv.org/html/2607.17967v2) · [官方代码](https://github.com/microsoft/MoGe/blob/main/moge/model/v3.py)

从仓库根目录执行的便携核查命令如下。

```sh
shasum -a 256 assets/diagnostics/moge3_dev_scene_split_20261203.json
python3 scripts/verify_repository.py
git diff --check
```

## 证据与核验

清单 SHA-256 为 `63c26cb9a647eca9b0615cb32876d540624c4b78bbe0878a36095802b262abb4`。从写出的 JSON 反查原始开发索引和 249 个场景编号，验证拟合 623 张 / 200 场景、留出确认 172 张 / 49 场景，两个集合场景与图像均互斥、并集完整。首批 20 个索引逐个核对为对应拟合场景最小官方索引。另与已有 dev795 逐图 CSV 核对 795 个 ID，分组覆盖与首图索引均通过。仓库便携检查通过，覆盖 354 个文件、666 个本地链接、14 个冻结脚本与 46 个历史证据哈希。git diff --check 通过。

## 结论、限制与下一步

已交付实验设计及可执行的样本顺序。首个执行阶段从官方 MoGe-3 ViT-L 固定一步和三步开始，在协调好的 Linux GPU 上先跑 NYU ID 497，再完成 20 张的稠密米制输出等价性与耗时核验。实际环境兼容性、速度差和自适应收益仍待实测。
