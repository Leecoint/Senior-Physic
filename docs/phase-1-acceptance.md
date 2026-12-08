# SP ONE Phase 1 交付与验收

验收环境为 Windows 10 Pro 22H2（19045）、Python 3.12.0、Node 24.22.3、pnpm 11.25.0 与本机 Chrome 158。Chrome 测试针对 Vite 生产产物，使用独立临时数据库。复验入口为 `scripts/verify.ps1`。安装、完整 HTTP API 和 Phase 2 接入说明见 [项目 README](../README.md)。

## 六个里程碑

| 阶段 | 验收内容 |
| --- | --- |
| M1 工程基础 | 项目内依赖、本地 HTTP 运行壳、内置静态资源、SQLite 与服务适配器 |
| M2 公共框架 | 五页导航、秒级时钟、快捷设置、双语、全局软键盘及离线拼音 |
| M3 Study | 会话管理、NDJSON 流式回复、离线数学公式、朗读及按住说话 |
| M4 Resources | 合集、模拟下载、四类本地媒体、PDF 翻页缩放、音视频进度条和小组占位 |
| M5 To-Do 与 Apps | 多笔记、自动保存与重试、待办恢复、手写与撤销、可扩展空状态 |
| M6 集成 | 40 张双语截图、触点检查、离线五页流程、后端与 Chrome 重启数据恢复、部署模板 |

## Windows 回归

| 检查 | 结果 |
| --- | --- |
| TypeScript 与 Vite 生产构建 | 通过。锁定的 PDF.js legacy 代码有构建期 `eval` 警告，预览接口保留 `isEvalSupported: false` |
| 后端单元测试 | 15 项通过，覆盖迁移、持久化、注入式服务、资源读取与 Range、并发保存 |
| M2–M5 Chrome 冒烟 | 4 套通过，包括首页键盘与全屏、Study 流式与语音、全媒体及视频全屏、笔记保存失败与重试 |
| M6 Chrome 集成 | 通过。快捷设置、拼音问答、KaTeX、语音 Mock、四类媒体、待办与手写、Apps 连续完成 |
| M6 重启恢复 | 停止后端和 Chrome 后，用原端口、SQLite 文件及隔离浏览器配置重新启动。逐项比较 API 快照并验证界面恢复 |
| M6 离线与运行时错误 | 禁用 Service Worker，拒绝非本地 HTTP(S) 与 WebSocket。跨页操作及重启后的页面检查中，外链请求、Console error、未捕获异常均为 0 |

## 视觉与触屏

| 视口 | EN | 简体中文 |
| --- | --- | --- |
| 1280×720 | 5 页通过 | 5 页通过 |
| 1280×800 | 5 页通过 | 5 页通过 |
| 1920×1080 | 5 页通过 | 5 页通过 |
| 1800×900 | 5 页通过 | 5 页通过 |

自动检查覆盖页面和关键标签的横向尺寸，并在软键盘打开后对快捷设置关闭按钮、Study 输入及操作区、小组邀请码表单、待办编辑与工具栏执行触点命中检查。普通界面文字禁用误选，输入区保留选区编辑。资源与历史列表可纵向滚动。截图在 `.cache/qa/<宽>x<高>/<语言>/<页面>.png`，1800×900 设计稿对照为 `.cache/qa/design-comparison.png`。

与五张原稿相比，首页增加蓝牙图标，Study 增加历史删除，Resources 加入真实样本，To-Do 增加任务控件和画布辅助操作，Apps 保留极简空状态。系统文案、日期和空状态随语言切换。种子示例会话和笔记属于已保存的内容，按原文显示。

## 设备验收范围

已在 Windows 静态检查 `setup.sh`、`start-kiosk.sh` 的 Bash 和 POSIX 模式语法、内嵌 Python、模板路径和 LF 行尾。Ubuntu 18.04 ARM 的独立 Python、实际 Chromium 编解码、systemd 和图形自启、触控与真实音频设备仍须上机核对。部署命令和上机检查项见 [Ubuntu 18.04 ARM Kiosk 部署](../deploy/ubuntu/README.md)。
