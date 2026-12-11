# 2026-12-11 · Depth Pro 2 H+ 同协议对照

- Codex 执行和复核，未记录人工复核。
- 分支为 `docs/final-report-draft`，本轮未提交。
- 工作日期为 2026-12-11（Asia/Shanghai）。

## 目标和改动

用原始 Depth Pro 2 H+ 对照已冻结的 MoGe-3 固定一步及其单倍率版本。新增独立入口，复用现有 NYU 评价函数和已归档的 654 张 MoGe-3 逐图表。先在注册的开发图 497 检查官方 RGB-only 米制输出，再使用同一配置进行测试。没有重新预测 MoGe-3 或重新拟合倍率。

## 输入与关键命令

在个人服务器 scratch 创建单独 venv，继承已安装的 CUDA PyTorch 作为只读依赖。固定 Apple 源码提交及 H+ 配置、H+ 和焦距 safetensors 权重。服务器直连官方下载超时，改在本机获取官方文件后上传；两边的权重 SHA-256 一致。共享 RTX A6000 使用 Torch 2.9.1+cu128、BF16 autocast、单图原始 RGB 480×640。官方源码和权重、复现命令以及数据协议见[结果目录说明](../results/part3-improvement/depthpro2h_test654_20261211/README.md)。共享 GPU 快照记录可用显存及利用率，不将共享环境计时用于跨模型速度排名。

运行 `python scripts/check_nyu_protocol.py`、`python scripts/check_nyu_diagnostics.py`。以手工构造的三图两场景例子验证配对差符号、区间和改善计数。用新入口在旧归档逐图结果上复现原 MoGe-3 的三个配对 AbsRel 区间。

## 证据与核验

开发图 497 输出为 480×640 float32，全部深度有限且为正（0.539–3.011 m），官方估计焦距为 530.516 px。记录了服务器输出和预测哈希。
本机使用已校验的 NYU 文件复算五项指标，与服务器最大差约 1.4e-17，预测哈希一致。见[单图证据](../results/part3-improvement/depthpro2h_test654_20261211/smoke497.json)。

正式阶段 A6000 启动时可用 24,317 MiB，利用率 10%。H+ 完整导出 654 张一次，评价发现 5 张原始预测含 827 个正无穷像素，显式拒绝 H+ 完整分数。服务器再次读完全部原始预测并核对哈希，本机对全部 5 个异常图复核数值和 GT 支持，其中 284 个正无穷落在有效 GT 区域。用已有 MoGe-3 逐图成绩按 215 场景重采样 2,000 次，复算全图、带外和边界带 AbsRel 的配对区间及附加指标。[证据和三行对照](../results/part3-improvement/depthpro2h_test654_20261211/README.md)

执行 `git diff --check` 和 `python3 scripts/verify_repository.py`，均通过。

## 结论、限制与下一步

原始 H+ 在既定协议下没有可用于排名的成绩，涉及它的配对区间无法计算。完整预测及失败证据已保留，现有 MoGe-3 结果和冻结参数继续有效。接续从结果目录阅读异常审计和区间，无需重复导出。
