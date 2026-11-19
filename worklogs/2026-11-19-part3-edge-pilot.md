# 2026-11-19 · Part 3 恢复开发与边缘感知细化初试

- 执行者 / GitHub账号：Codex 本地执行；未绑定成员，不声称他人贡献。
- AI辅助工具与人工复核：Codex 读取课程 PDF、诊断与代码，在本地运行；暂无人工复核。
- 任务ID / 分支 / commit：T05，接手 `docs/midterm-qa` / `4d29c89`，干净；初试完成时变更未提交、远端未核查；随后GitHub同步记录见下节。
- 工作日期与时区：2026-11-19，Asia/Shanghai；确切起止未记录。

## 目标和改动

用户要求继续 Part 3 并讨论优化方向。核对本地课程 PDF 5.3/6.2 节与已有诊断，选择 Direction C；先固定一组配置，运行有、无图像引导与原始预测的开发集对照。新增独立入口/配置、精简证据、Part 3 说明及交接。未动 Part 1/2 实验和数据路径。

## 输入与关键命令

NYU 正确的本地 redownload 文件、官方 splits、原位 legacy 工作线的 795 张 float32 预测都存在。沿用原位 Python 3.12.6 环境（NumPy 2.2.6、SciPy 1.15.3、h5py 3.12.1）；Apple arm64 CPU，无新依赖、无 SSH 或 GPU。实际路径见忽略的 `LOCAL_CONTEXT.md`；以下变量指向实际输入，输出使用未存在的目录。

```bash
"$PROJECT3_DIAG_PYTHON" scripts/pilot_nyu_edge_refinement.py \
  --dev-run "$PROJECT3_EXISTING_DEV_RUN" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" --output outputs/nyu_dev795_edge_pilot_20261119
"$PROJECT3_DIAG_PYTHON" scripts/check_nyu_diagnostics.py
"$PROJECT3_DIAG_PYTHON" scripts/verify_repository.py
git diff --check
```

[初试配置](../assets/diagnostics/dev795_edge_pilot_20261119.json)写于结果查看前；没有改动它来重跑或选择参数。加载官方划分元数据用于排除重叠；HDF5 完整文件哈希只用于完整性验证，实际仅按 dev 索引读取 RGB 与 filled depths。只读 mmap 原预测，全图非有限失败、固定裁剪、GT 支持、预测裁剪及逐图等权保持。配置、预测、数据、协议等哈希在汇总。计时为每张图 CPU 后处理和导向图构建，不计加载/评价/推理。

## 证据与核验

实际完成 795 图、3 组，2,385 行指标及 6 个原固定案例。[结果与解读](../results/part3-improvement/dev795_edge_pilot_20261119/README.md)、[汇总](../results/part3-improvement/dev795_edge_pilot_20261119/summary.json)。原始逐图指标与冻结 CSV 最大差异 0。人工构造的常深度面、常量导向等同无引导、对齐阶跃的引导保护及零混合恒等检查通过；既有诊断契约及归档检查通过。

归档三文件与输出副本逐字节匹配；由逐图表独立重算三组的全图及区域均值，误差小于 `1e-12`，三组 795 个样本及有效像素计数完全一致。配置、runner 和评价协议 SHA 与运行汇总匹配。仓库检查通过（324 文件、576 本地链接、14 冻结脚本、46 历史证据哈希），`git diff --check` 通过。

亮度引导相对原预测：边界 0.14598837497 → 0.14530643652，全图 0.11794486780 → 0.11783533595，带外 0.11303772842 → 0.11304135380。带外项未通过；普通平滑的 RMSE 略低于引导。不要用近似舍入隐去带外退化，不宣布完成正式改进。

## 结论、限制与下一步

完成一次固定配置开发初试，未从开发结果选择参数，未接触测试样本、冻结方法、实施应用或保存新完整预测。下一位先写明局部门控规则：用原始预测定位已有深度跳变，再用同门控有/无 RGB 引导、原始预测比较；不以 GT 边缘作输入，不反复试多个研究方向。

## GitHub同步验收（2026-11-19）

用户要求同步GitHub。接手时 `docs/midterm-qa` 有本记录列出的未提交变更，保留全部内容；获取远端后确认HEAD与origin/docs/midterm-qa均为4d29c89，无待拉取提交。默认网络首次DNS失败，使用授权联网通道fetch成功，没有更改仓库地址或凭据。为本轮实验另建 `feat/nyu-edge-pilot`，不在文档分支混入新的实验提交。

本次同步不运行新推理、完整数据评价或参数搜索。复核2,385行CSV为3组各795图，索引/有效支持一致；15个汇总均值误差小于1e-12，配置/runner/协议/区域计划4项SHA与summary一致，3份归档与原outputs副本SHA一致；失败的带外条件仍为false。既有check_nyu_diagnostics.py合成/归档检查通过；verify_repository.py为324候选文件、576链接、14冻结脚本与46历史JSON保持原hash，diff检查通过。

本次提交仅归档已有初试及同步说明，不声称配置在实验前已经Git预注册，也不改变固定配置初试、未冻结/未测试的性质。下一实验仍需另按Part3规则推进，不能由“同步”指令自动启动。
