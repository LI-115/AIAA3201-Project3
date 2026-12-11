# 2026-12-10 · 三步细化受益图的共同特征

- Codex 实施与检查，人工复核待进行。
- 分支 `docs/final-report-draft`，修改保留在本地。
- 日期为 2026-12-10，Asia/Shanghai。

## 目标和改动

以固定一步为基线，使用已完成的 623 图分数与误差，解释 219 张三步受益图的共同特征，并比较可在推理前计算的 RGB 判据与已有第一步分数。[分析与结果](../results/part3-improvement/moge3_fit623_characteristics_20261210/README.md)

## 输入和关键命令

按固定名单及 SHA-256 校验 NYU；仅加载拟合图的 RGB 和对应场景字段。既有误差来自归档 CSV。按 200 个拍摄场景分五折，每折作交叉预测。比较固定分位预算下的选择结果，按场景对已有折外选择重采样。未新增 GPU 推理，未使用确认集或测试集。

```bash
python3 scripts/analyze_moge3_fit_characteristics.py --data "$NYU_DATA" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json \
  --fit-table results/part3-improvement/moge3_fit623_20261210/per_image.csv \
  --output "$MOGE3_CHARACTERISTICS"
python3 scripts/verify_repository.py
git diff --check
```

## 结论与接续

有益图的按图粗尺度边缘比例中位数为 13.78%，其他图为 11.89%。RGB 岭回归在同样预算下比第一步变化值更能识别有益图，但最接近的约 25% 续算规则仍略高于固定一步的边界带和全图误差。保持固定一步为基线，保留探索结果，未冻结阈值或部署规则。

## 证据与核验

复跑 RGB 提取和分析，两次描述统计及排名结果完全一致。单独对照原始结果逐条复算 623 个边界收益，核实 219 个正收益、155 个低预算续算样本和无重复 CSV 字段。脚本编译、仓库文件与冻结证据检查和 diff 空白检查均通过。
