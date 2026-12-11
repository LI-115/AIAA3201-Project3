# 2026-12-11 · 深度结果提交包与解压验收

- 执行者为 Codex，按用户授权在本机打包。
- 人工复核尚未记录。本轮运行了自动解码与 macOS 原生播放检查。
- 分支为 `docs/final-report-draft`，起始 HEAD 为 `6bfa2bc`，本轮未提交。
- 工作日期为 2026-12-11（Asia/Shanghai），起止时间未记录。

## 目标和改动

将正式 70 帧 RGB、DAV2-S 和 VDA-S 对照视频，以及三组 MoGe-3 原始与冻结单倍率同焦点虚化打包到 `outputs/submission/depth_results.zip`。视频和图片逐字节复制，英文 `README.txt` 指明展示顺序、色标、校准系数和共享渲染设置。同步了最终报告说明、提交清单入口、状态及交接记录。没有运行推理、虚化渲染或测试集评价。

## 输入与关键命令

- 视频取自 `outputs/course_video_comparison_20261112/rgb_dav2_vda.mp4`。按 [正式视频汇总](../results/video-comparison70/summary.json) 的 `video_sha256` 校验。
- 总览取自 [报告图](../reports/final/figures/moge3_calibration_blur_development.png)，三组全尺寸 PNG 取自 `outputs/moge3_calibration_blur_final_20261210/`。按 [虚化汇总](../results/application/moge3_calibration_blur_20261210/summary.json) 的 `panel_sha256` 和各案例 `files_sha256` 校验。
- 用 Python `zipfile` 显式写入 12 个文件。随后运行 `unzip -t outputs/submission/depth_results.zip`、`shasum -a 256 outputs/submission/depth_results.zip`，再用 `unzip -q outputs/submission/depth_results.zip -d "$qa_dir"` 解压到新的临时目录。核对解压后的完整文件清单和 11 个媒体哈希。用本地 OpenCV 4.10 的 FFmpeg 后端逐帧读至末尾，Pillow 11.3 对每个 PNG 执行 `Image.verify()` 并重新打开执行 `Image.load()`。用 Swift 调起 macOS AVPlayer 播放解压的视频，等待到达片尾事件。

## 证据与核验

- ZIP 为 6,138,896 字节，CRC 完整性检查通过，SHA-256 为 `07ecaca3ef7c6a65fe9c8c0c83370a921671c0c4ed9d628103b88d0e302a96b9`。解压后的 11 个媒体 SHA-256 全部与对应归档证据一致。
- `video/rgb_dav2_vda.mp4` 为 H.264，1920×400，24 fps。完整解码 70 帧，AVPlayer 在 2.917 秒收到播放到末尾事件。原生检查使用无窗口播放器。
- `background_blur/comparison.png` 为 2356×1178 RGBA 总览。目录 `01_dining_room_1426`、`02_bathroom_0722`、`03_glass_entrance_0458` 位于 `background_blur/`，每个含 `rgb.png`、`original_blur.png`、`calibrated_blur.png`。九张全尺寸 PNG 均为 640×480 RGB，十张 PNG 均成功读取像素。

- `git diff --check` 和 `python3 scripts/verify_repository.py` 通过。本次仓库检查覆盖 422 个文件、818 个本地链接和 46 个归档证据哈希。

## 结论、限制与下一步

本机提交用 ZIP 已完成。提交前从上述路径取包并可用记录的 SHA-256 复核。Canvas 尚未提交，本轮未访问 Canvas。
