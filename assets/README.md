# 固定资产与来源清单

本目录存元数据，不存模型、数据集或第三方源码。引用及使用条件见 [THIRD_PARTY_NOTICES](../THIRD_PARTY_NOTICES.md)。

证据内部的历史文件hash可能指向转换前的原文件（例如原审计JSON）；当前导出文件的hash以export_provenance中的repository_sha256为准。未转换的模型、代码、CSV及预测hash含义保持原样。不要为让旧hash匹配导出路径而改写历史记录。

| 文件 | 用途 |
|---|---|
| [video/course_protocol_20261111.json](video/course_protocol_20261111.json) | 用户转述老师的min(源帧数,100)规则、指定70帧源hash及证据边界 |
| [course_sources.json](course_sources.json) | 从原课程PDF提取的官方链接，PDF不再分发 |
| [export_provenance.json](export_provenance.json) | 原14脚本hash、46份JSON的原/导出hash及路径转换说明 |
| [framewise_checkpoint.json](framewise_checkpoint.json) | DAV2官方权重来源及hash |
| [nyu_data_validation.json](nyu_data_validation.json) | 正确NYU副本的完整读取/哈希核验 |
| [unidepth/source_manifest.json](unidepth/source_manifest.json) | 固定UniDepth commit、192个源码文件hash、8个省略演示媒体 |
| [unidepth/checkpoint_manifest.json](unidepth/checkpoint_manifest.json) | HF固定revision、URL、字节数和hash |
| [vda/manifest.json](vda/manifest.json) | 官方离线relative Small源码归档/47文件hash、权重固定revision/字节数/hash和时序常量 |
| [vda/linux_cuda121_install.json](vda/linux_cuda121_install.json) | 实际Linux Python3.12/CUDA12.1 wheel版本、官方hash及缓存核验范围；实际完整版本另见GPU pip freeze |

UniDepth准备入口：

```bash
# 从官方固定来源准备
python3 scripts/prepare_unidepth_assets.py
# 或从原实验目录导入（仅复制清单中的已核验文件）
python3 scripts/prepare_unidepth_assets.py --local-project /absolute/path/to/existing/project
python3 scripts/unidepth_assets.py --root . --skip-data
```

准备器还创建被忽略的 `.unidepth_bundle_manifest.json` 供原安装/审计脚本使用；它不是Git中已发布的实验结果。已有不匹配文件停止，不自动覆盖；没有网络或本地正确资产时不会伪称准备成功。

关键版本：UniDepth代码 `8d8cfe4c7ee15297099983607febf0d4f32eb3d6`，模型revision `038c238f06c87b6c2f5b3749fd51fbf442b1f218`；DAV2代码 `a561b849ebae10a6f5ef49e26c83cbbcd36c71bf`。VDA推理代码固定为 `4f5ae23172ba60fd7bc11ef671cca678842c7072`；`python3 scripts/vda_assets.py` 准备，`--verify-only` 复核。本地实际下载/核验与CPU小尺寸smoke见 [证据](../results/part2b-video/README.md)，CUDA FP16 / 518的1/23帧现已验证通过。
