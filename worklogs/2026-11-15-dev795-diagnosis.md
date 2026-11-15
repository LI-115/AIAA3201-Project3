# 2026-11-15 · 中期dev795误差诊断，到此停止

- 执行者 / GitHub账号：Codex本机CPU分析；A/B仍为建议，未绑定成员。
- AI辅助工具与人工复核：Codex实现/执行/查看6个静态案例和总览；本诊断尚无额外人工案例复核。
- 任务ID / 分支 / commit：T04 / analysis/dev795-diagnosis，起点530402a；诊断规则先提交baa9de6，结果提交见Git。
- 工作开始/结束与时区：2026-11-15，Asia/Shanghai；全795统计/作图阶段15:04:29–15:04:49，后续解释/检查及最终提交时间见Git。

## 目标和改动

用户明确中期做到诊断即停止，实际改进和实验留待之后。本轮只用已完成UniDepth dev795预测做描述性诊断、图表/固定案例与假设，不运行改进、拟合、搜索、消融、新测试评价或应用。AGENTS/STATUS先写停点，assets/diagnostics/dev795_20261115.json在查看新统计前提交baa9de6，之后未按结果回调分组/阈值。

接手docs/video-human-review头530402a干净，既有T04未被占用记录；新建独立analysis/dev795-diagnosis，保留视频、用户反馈和存储保全内容。新增diagnose_nyu_dev.py、轻量契约/档案检查、CPU依赖清单和入库证据，更新Part2-A/Part3、状态、交接/提示词及日志。

## 输入与关键命令

本地原dev运行outputs/server_results/unidepth_dev795_20261110T072104Z及NYU文件存在；复用原位本地CPU检查解释器，无环境移动/重装、无SSH/GPU。完整实际路径仅见LOCAL_CONTEXT。

```bash
"$PROJECT3_DIAG_PYTHON" scripts/check_nyu_diagnostics.py
"$PROJECT3_DIAG_PYTHON" scripts/diagnose_nyu_dev.py \
  --dev-run "$PROJECT3_EXISTING_DEV_RUN" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" --output outputs/nyu_dev795_diagnosis_20261115
```

解释器Python3.12、NumPy2.2.6、SciPy1.15.3、h5py3.12.1、Matplotlib3.10.1。数据/划分及原dev预测/summary/CSV全部SHA匹配已冻结审计。对NPY只读mmap，不产生新预测。GT按dev795索引读取，RGB只读取6个选择出的开发案例；读取官方划分元数据核对顺序/不交叉，HDF5整体字节hash校验不构成test样本分析，没有test GT/RGB行或预测分析。

评价支持保持filled depths米、crop45:471/41:601、GT[.001,10]、预测裁剪、全图非有限显式失败、逐图等权、无GT尺度对齐。新辅助统计按每图/区域后等权，空区域不入均值并报告支持图像/像素数。固定距离区间[.001,2)/[2,4)/[4,6)/[6,10]；GT相邻有效差≥.10m、两端点和半径3方窗扩张定义跳变带。没有语义/反光/细物体标注或阈值搜索。

## 证据与核验

DEV795_DIAGNOSIS_OK：全图AbsRel0.11794486779972206、RMSE0.4303729397131201、δ1 0.8841730783020977；诊断支持核对与原795逐图CSV及summary最大差异均0。这是既有预测的支持/索引检查，不是重新推理或新基线实验。

[诊断索引](../results/part3-diagnostics/README.md)、[汇总](../results/part3-diagnostics/dev795_20261115/summary.json)、[区域表](../results/part3-diagnostics/dev795_20261115/regions.csv)、[病例/选择规则](../results/part3-diagnostics/dev795_20261115/cases.json)、[源/导出hash](../results/part3-diagnostics/dev795_20261115/archive_provenance.json)。原始预测/空间像素统计留忽略outputs，15个JSON/表/图按字节复制入库。

主要发现：每图AbsRel中位0.09823、95分位0.25614、最大0.93796；近段[.001,2)为0.16775，中段[2,4)0.10569，远段[6,10]0.18251（仅272图含远段）。近段符号偏差+13.11%、远段−9.88%，未校正预测。跳变带/其余区域AbsRel0.14599/0.11304，670/795图前者更高；但带内只有14.95%像素、贡献约20.17%现有AbsRel，大部分误差在带外，不能宣称边界是主要错误来源。

实际查看全部6张固定案例及总览：最差NYU0458/0452/0459、最近中位1426、最好1178、最大边界配对差0722。明亮入口/玻璃附近一些RGB与filled-GT结构差异明显，不能仅凭图判定物理深度谁正确；0458/0459外观相关，未读scene标签，不把它们当独立场景。固定图上误差0.5饱和仅用于显示，数值统计保留完整误差。

轻量检查覆盖精确边界宽度、无效GT不造边缘、深度端点、符号误差、案例排序/去重、全图NaN失败、test或不完整运行在数据访问前拒绝。精简档案逐文件SHA、795行冻结指标一致、5565行条件统计、逐图分组互斥穷尽、加权还原全图AbsRel和区域等权均值已独立核对。CI加入同一轻量检查，无数据/模型下载。

## 结论、限制与下一步

T04验收已完成：诊断图表、固定ID、可复核统计与一个未来待验证假设齐全。假设为边界局部信息可能提供部分改善空间；后续需控制距离/内容/filled-GT混杂并检验带内收益与带外/全图损害，当前没有选定或实现算法，不能宣布已证明改进有效。

**按用户要求，中期工作到诊断停止。** T05/T06、选参、消融及新test654评价留待以后恢复，不由旧计划自动接续。本轮没有新模型/视频推理、test数据分析、服务器操作、文件清理或环境迁移，原14冻结脚本/46历史JSON及全部基线预测保持。下一位读取本诊断和停点后，先用于中期展示；实际改进需待用户之后恢复该阶段。

## 本轮最终检查

- `scripts/check_nyu_diagnostics.py`：NYU_DIAGNOSTIC_CONTRACT_OK和NYU_DIAGNOSTIC_ARCHIVE_OK，精确区域规则/失败条件/案例选择，以及全部精简SHA/795行冻结指标/5565区域行均通过。
- `scripts/verify_repository.py`：PASS，270候选文件、375本地链接，14冻结脚本与46历史JSON不变；范围为档案一致性，不是新模型评价。
- Python编译检查两新脚本PASS，`git diff --check`通过；源脚本/协议/预声明计划SHA与运行summary一致。新档案/计划/日志未检出机器绝对路径或pip本地URL。
- 完整统计/作图仅执行一次，无模型推理；后续核验读取CSV/源hash及既有档案，不重算GPU。GitHub最终CI与头提交以新PR检查项为准。
