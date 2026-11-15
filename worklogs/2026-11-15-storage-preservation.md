# 2026-11-15 · 服务器空间核查与本地补备份

- 执行者 / GitHub账号：Codex辅助，用户LI-115重新完成SSH认证；A/B未绑定。
- AI辅助工具与人工复核：本机终端/只读SSH、SHA核验、增量rsync；备份字节核验已执行，清理方案尚未由人类决定。
- 任务ID / 分支 / commit：存储保全 / chore/storage-preservation（基于feat/vda-preparation） / 起点74af1b3；本次提交见Git。
- 工作开始/结束与时区：2026-11-15，Asia/Shanghai；实际远端清单UTC时间见结果JSON，提交/CI时间以Git为准。

## 目标和改动

用户转发管理员满盘通知，询问是否应备份到本地。本轮范围是核查和补备份，不自动扩大为删除环境、全home清理或新模型实验。接手分支干净；保留已冻结14脚本、46份历史JSON及原结果。新增只读audit_local_preservation.py、精简保全证据和清理条件说明，更新setup/状态/交接及日志索引。

## 输入与关键命令

先检查本机空间约18GiB，已有原outputs约1.7GiB、新视频outputs约102MiB。实际执行（物理路径用LOCAL_CONTEXT值，不入Git）：

```bash
python3 scripts/audit_local_preservation.py \
  --legacy-root "$PROJECT3_LEGACY" --data "$PROJECT3_NYU_DATA" \
  --splits "$PROJECT3_NYU_SPLITS" \
  --output downloads/preservation_20261115/local_inventory.json
```

初次SSH免交互认证失败；用户重新登录后实际复用成功。对home直接du出现0，随即检查符号链接/项目stat，确认原home别名指向disk2，项目存在，再以跟随后的目录统计；没有声称文件丢失。disk1可用440.61GiB、disk2可用646.82GiB、系统盘可用12.92GiB，自己的home约26.95GiB。管理员通知是用户转发证据，当前df是独立实查，两者时点不同。

远端Python以-B从SSH标准输入执行，只读取指定项目目录与共享资产，清单直接写本机downloads，不在远端创建临时归档。记录文件大小/SHA且检查读取期间未变化；采集三个解释器pip freeze（全部returncode0）、pyvenv/.pth、基础Python/Conda元数据。没有导入Torch进行推理。共享数据、划分、视频、三权重全部SHA匹配冻结记录。

按本地SHA索引与Git commit74af1b3比对，选定554文件中404已有本地内容，150需补传。实际使用rsync的 `-a --no-owner --no-group --ignore-existing --from0 --files-from`，经已有SSH连接直接传至全新本地备份目录；文件列表使用NUL分隔，不在远端打包。远端选定约1.80GiB内容中，仅传1,169,941字节。机器连接、源根及本地备份绝对路径仅在忽略LOCAL_CONTEXT/私有清单。

## 证据与核验

- LOCAL_PRESERVATION_OK：376文件、136项冻结SHA一致；完整NYU两划分预测、70帧DAV2/VDA浮点、输入/视频/图、数据及权重匹配；15场景双目预测齐全。不是重新评价GT。
- REMOTE_BACKUP_VERIFIED：补传150文件逐一大小/SHA相符；404既存文件再次核对，Git引用以不可变commit对象读取，避免后续文档修改破坏保全引用。
- [本地摘要](../results/preservation/20261115/local_summary.json)、[远端补备份摘要](../results/preservation/20261115/server_backup_summary.json)、[保全索引/候选说明](../results/preservation/20261115/README.md)。完整原清单、来源映射、环境元数据与核验记录另复制到备份目录，个人路径未导出Git。
- 原始NYU预测字节/hash与11月10日冻结一致；正式视频NPZ/hash与11月12日结果一致；无指标、模型或协议变更。
- 本地备份目录保存新增文件和明确的已有文件映射，不是全home/完整Linux环境二进制备份。缓存、VS Code状态及凭据未备份。两个本地位置在同一电脑上。

## 结论、限制与下一步

核心结果本已有完整本地副本，本轮补齐缺失的小型代码/日志/环境规格；当前选定科研内容已核验保全。没有删除任何服务器文件，也未移动原环境。共享资产已验证，可为后续减少重复副本提供依据。

home仍约27GiB，pip缓存、下载包、重复数据及旧VS Code版本是候选；独立du体积不可简单相加为回收量。当前仍保留framewise/UniDepth父子依赖；VDA仅保存规格，不能宣称完整环境备份完成后直接删除。下一步若用户要求清理，先检查活动会话并明确目标，按清单处理，不触及共享目录/其他用户文件。实验侧仍待人工视频复核及dev795诊断，本轮没有开展新实验。

## 本轮检查

实际全文件/冻结SHA核对与554文件补备份验证均PASS。只读工具对已有输出文件的覆盖请求在读取前拒绝，原清单SHA不变；没有为此重新执行模型。仓库检查初次拒绝setup中新写的机器绝对共享路径，已改用PROJECT3_SHARED_ROOT占位，实际值只留忽略LOCAL_CONTEXT，复查PASS：245候选文件、325链接、14冻结脚本与46历史JSON保持原hash。`git diff --check`通过。源码、精简证据和日志在独立存储分支提交，视频PR #1保留原头，不覆盖其结果。
