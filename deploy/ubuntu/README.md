# Ubuntu 18.04 ARM 设备准备

Phase 1 的开发与验收平台为 Windows 10。设备选型冻结后，记录下列检查结果再制作 ARM 安装包。

1. 运行 `uname -m`、`dpkg --print-architecture`、`ldd --version`，记录板卡、系统镜像和可写数据目录。
2. 确认系统镜像允许独立 Python 3.12、venv、SQLite 和浏览器。保留系统 Python 3.6，在设备上用独立解释器创建项目 .venv，并为实际 CPU 和 glibc 准备匹配的依赖包。Windows 的 .venv 不能跨平台复制。
3. 记录 Chromium 的可执行文件、版本、图形会话和媒体解码能力。es2018 / chrome80 是前端构建目标，实际 PDF、触屏及媒体能力要在板卡上验证。
4. 将构建好的 frontend/dist、backend 和脚本复制到设备安装目录。给运行账号 data/ 写权限，使用项目环境启动本地服务，访问 /api/health。
5. Milestone 6 将提供开机启动配置。计划由 systemd 管理后端，图形用户会话在服务就绪后执行 `chromium-browser --kiosk http://127.0.0.1:8765/`，实际可执行文件名以设备为准。
6. 实机验收覆盖冷启动、离线运行、字体、PDF 翻页、音视频拖动、软键盘拼音、手写与断电重启后的数据恢复。
