# 2026-12-10 · MoGe-3 固定步数验证入口和输入预检

- Codex 实施，人工复核待进行。
- 分支 `docs/final-report-draft`，本轮保留为本地修改。
- 2026-12-10，Asia/Shanghai。未记录起止时间。

## 目标和改动

准备独立的 Linux 环境安装脚本和 NYU 固定 1/3 步验证脚本。先交付官方模式的输入检查、米制输出比较和计时入口。更新 Part 3 README、项目状态、交接与工作日志。[执行入口](../docs/parts/part3-improvement/MOGE3_EXPERIMENT_PLAN_20261203.md)

## 输入与关键命令

通过 `git ls-remote https://github.com/microsoft/MoGe.git HEAD` 查得固定提交 `74fbce054ebed49800de42d0ad0e83495065719a`，核对上游安装配置、权重加载接口和 FlexGEMM 依赖。首批图只读 20 个开发集 ID 的 RGB、filled GT 和划分。训练和测试清单用于核对协议索引，数据读取仅限 smoke 子集。路径见本地上下文。

```bash
bash -n scripts/setup_moge3_smoke.sh
python3 scripts/moge3_nyu_smoke.py --preflight --count 20 \
  --data "$NYU_DATA" --splits "$NYU_SPLITS" \
  --manifest assets/diagnostics/moge3_dev_scene_split_20261203.json
python3 scripts/verify_repository.py
git diff --check
```

## 证据与核验

仓库命令中的 Python 预检使用现有本地 CPU 审计环境。已核对 NYU、split、名单三份哈希，读取 20 张真实开发图的 RGB/GT，确认形状和评价区域，核查自比对误差为零。此项只验收输入和评价代码。安装脚本语法及 diff 空白检查通过，仓库检查覆盖 357 个文件、674 个链接、14 个冻结脚本及 46 个证据哈希。SSH 到服务器返回 `Permission denied (publickey,password)`，本轮没有可用的 GPU 或驱动读数。

## 结论、限制与下一步

恢复授权 SSH 会话后检查共享 GPU、驱动和可用空间。随后安装独立环境，先执行 ID 497 的 FP32 固定步数验证。Linux 安装脚本、模型推理、逐步深度一致性和耗时尚待服务器实测。

## 服务器接续

用户重新登录后复用 SSH 会话成功。课程共享 NYU 文件可读。检查时 A6000 为 0% 利用率，显存占用 10,537 MiB，其中一项占 10,172 MiB。驱动为 570.211.01。home 所在磁盘仅余 3.7 GiB，改用课程机个人 scratch，当时文件系统余 69 GiB。系统 Python 缺少 pip，借用已安装的 3.12.16 解释器，在 scratch 单独安装 uv 0.13.13 并创建新 venv。具体路径见忽略的本机上下文。

将本机浅克隆的官方固定源码、验证脚本及名单传到个人 scratch。服务器无法直连 Hugging Face，本机下载的 1.48 GB 权重已与预期 SHA-256 匹配，上传后在服务器重算 SHA-256，和本机及作者公示值一致。首次 uv 自动选择下载了 CUDA 13 依赖，停止该安装后显式固定 PyTorch 2.9.1+cu128 与 torchvision 0.24.1+cu128。用户确认共享 GPU 已协调，可先执行一张短验证。启动推理前重新核查 GPU。

安装完成，`uv pip check` 校验 93 个依赖。确认 Python 3.12.16、PyTorch 2.9.1+cu128、Triton 3.5.1 和 FlexGEMM 1.0.0，CUDA 可用。首次 GPU 命令在源码预检发现 189 个 AppleDouble 元数据文件。将它们移到独立目录后，Git 预检确认源码树洁净。首图执行时仅到过一个开发图 ID 497。第一次重复输出超过登记容差，随后更新 runner 为先保存每次预测、比较指标与判定，再以非零状态退出。原容差保持。

| 步数 | 全图 AbsRel | 跳变带 AbsRel | 三次同步计时平均 |
|---|---:|---:|---:|
| 1 | 0.0768232 | 0.0778071 | 438.49 ms |
| 3 | 0.0771728 | 0.0782186 | 619.47 ms |

两组深度均为有限的 480×640 米制输出。固定一步的三次运行和逐步导出通过像素容差。固定三步的两个重复运行及逐步导出均超出容差，最大偏差约 0.0114 m，每次有 1,121–1,586 个像素失配。三步各预测的全图 AbsRel 最大差约 0.0000006。单图显示省去后两步能缩短耗时，完整因果或泛化判断留待后续。通过 SSH 取回原始 NPZ 后，本地用同一张 filled GT 独立复算整图及区域指标、重算每次像素比较，与服务器摘要一致。完整 NPZ 留在忽略的 `outputs/moge3_nyu497_20261210`，可用 `shasum -a 256 outputs/moge3_nyu497_20261210/nyu_0497.npz` 核对。[紧凑摘要及原始输出哈希](../results/part3-improvement/moge3_smoke1_20261210/summary.json)

当前通过安装和首图预测，像素一致性待解决。下次在同一张图上测更完整的官方重复波动，并定位稀疏细化或逐步米制恢复中出现差异的位置，再决定已登记一致性检查如何适用于后续验证。20 张 GPU 扩展及早停方案仍在待办。
