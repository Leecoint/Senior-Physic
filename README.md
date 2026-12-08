# Senior-Physics

SP ONE 智能学习音响触控系统。Phase 1 使用 React 18、TypeScript、Vite、Flask 和 SQLite，生产前端与本地 API 由同一个环回服务提供。字体、Lucide 图标、拼音词库、KaTeX、PDF worker 与示例媒体均随项目发布。设备状态、AI、语音和小组加入使用本地 Mock。

## Windows 10 安装、启动和验证

使用 Python 3.12、Node 24、pnpm 11.25.0 以及 Chrome 或 Edge。从仓库根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

打开本机 `http://127.0.0.1:8765/`，在后端终端按 Ctrl+C 停止。首次安装需要包源访问，构建完成后运行只需本机。使用桌面窗口时，在另一终端运行以下任一命令（按实际安装路径调整）：

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" '--app=http://127.0.0.1:8765/'
& "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe" '--app=http://127.0.0.1:8765/'
```

开发时可另开终端运行 `pnpm --dir frontend dev`，Vite 将 `/api` 转发到本机后端。使用已安装的 Chrome 运行验收：

```powershell
.\.venv\Scripts\python.exe -m pip install --cache-dir .cache/pip -r tests/requirements-browser.txt
powershell -ExecutionPolicy Bypass -File .\scripts\verify.ps1
```

验证脚本依次执行 `pnpm --dir frontend build`（含 TypeScript 检查）、`python -m unittest discover -s tests -v` 和 M2–M6 五组 Chrome 测试。需要单独复验时，可用项目虚拟环境运行 `tests/smoke_windows.py`、`tests/smoke_study.py`、`tests/smoke_resources.py`、`tests/smoke_todo_apps.py` 或 `tests/smoke_e2e.py`。它们使用临时数据库。M6 将 40 张截图写入 `.cache/qa/<宽>x<高>/<语言>/<页面>.png`，并重启真实后端进程与 Chrome。结果见 [Phase 1 验收报告](docs/phase-1-acceptance.md)。

## Phase 1 功能

| 里程碑 | 交付 |
| --- | --- |
| M1 工程基础 | 本地运行壳、字体与 SVG、SQLite 事务初始化和四个后端服务契约 |
| M2 Home 与系统交互 | 秒级时钟、五页导航、双语 UI、快捷设置、全局触屏软键盘和离线拼音 |
| M3 Study | 对话历史、离线 KaTeX、流式物理回复、持久化、朗读和按住说话 |
| M4 Resources | 双语合集、模拟离线下载、PDF/PNG/MP4/WAV 应用内预览与邀请码入口 |
| M5 To-Do 与 Apps | 多笔记、可编辑任务、自动保存与重试、归一化手写与独立笔迹撤销、双语 Apps 空状态 |
| M6 系统集成 | 四种视口的双语截图、键盘触点检查、离线五页流程、重启数据恢复、一键回归和 Ubuntu Kiosk 模板 |

快捷设置保存语言、无线开关与已选设备、音量和亮度。最小亮度仍可操作，全屏由浏览器当前会话管理。点击任意业务文本输入可呼出软键盘，选择「中 / EN」切换输入方式。输入 `wuli` 后点「物理」上屏。

Study 公式支持 `\(...\)`、`$...$`、`\[...\]` 和 `$$...$$`。流式问答在成功完成后作为一轮数据提交。按住话筒，在按钮内松开填入示例识别文本，移出再松开取消。浏览器本地语音可用时用于朗读，否则显示可停止的模拟状态。切换语言会更新界面和新生成的回复，已保存的内容保留原文。

Resources 样本包含 2 份各两页的 PDF、2 张 1200×720 受力图、8 秒 H.264 MP4 和 8 秒 PCM WAV。各合集可引用内置样本，模拟下载持久化单条资源的可用状态。PDF.js 固定为 `3.11.174`，使用 legacy 构建和本地 worker，`getDocument` 显式配置 `isEvalSupported: false`。构建日志中来自 legacy 依赖的 `eval` 静态警告有记录。如需重建样本，可在本机项目虚拟环境安装 reportlab、Pillow 和 imageio-ffmpeg，再运行 `scripts/generate_samples.py`。

To-Do 支持切换笔记、勾选任务和恢复刚删除的任务。画笔、擦除与清空共用独立撤销栈。编辑约 350 ms 后自动写入，路由离开前刷写。失败后显示重试，版本冲突时可载入已保存版本。Apps 默认显示空状态，注册表提供扩展入口。

## HTTP API

所有路径由 Windows 和 Kiosk 共用的本地后端提供。服务仅绑定 `127.0.0.1:8765`。

| 方法与路径 | 请求和结果 |
| --- | --- |
| `GET /`、`GET /assets/…` | 生产前端以及本地静态资源 |
| `GET /api/health` | 返回 `status` 和 SQLite `schema` |
| `GET /api/system` | 读取语言、Wi-Fi/蓝牙、网络与外设、电量、音量和亮度 |
| `PATCH /api/system/{key}` | JSON `value`，保存 `language`、`wifi`、`bluetooth`、`network`、`paired_device`、`volume` 或 `brightness`。返回系统快照 |
| `GET /api/study/chats` | 返回会话 `id` 与 `title` |
| `POST /api/study/chats` | 创建空会话，返回 201 与会话概要 |
| `GET /api/study/chats/{id}` | 按发送顺序返回消息 `role` 与 `content` |
| `DELETE /api/study/chats/{id}` | 级联删除所属消息，返回 204 |
| `POST /api/study/chats/{id}/reply` | JSON `text` 与 `language`。以 NDJSON 返回 `delta`，提交完成后返回 `done` 与 `title`，失败返回 `error` |
| `POST /api/study/voice/speak` | JSON `text` 与 `language`，返回播放描述 |
| `POST /api/study/voice/transcribe?language=en` | 请求体为音频字节（最大 1 MiB），返回 `text`。语言可选 `en` 或 `zh-CN` |
| `GET /api/resources` | 返回 `collections` 和 `items`，含双语标题、类型与下载状态 |
| `PUT /api/resources/{id}/offline` | JSON `downloaded` 布尔值，保存合集条目的离线状态 |
| `GET /api/resources/{id}/file`、`HEAD /api/resources/{id}/file` | 读取可用资源，本地文件受允许列表保护；有效 Range 返回 206，越界返回 416 |
| `POST /api/resources/groups/join` | JSON `invitation`，返回 `status`，Mock 为 `unavailable` |
| `GET /api/notes` | 按更新时间返回笔记摘要 |
| `POST /api/notes` | JSON `title`，创建空笔记并返回 201 与完整笔记 |
| `GET /api/notes/{id}` | 返回标题、正文、更新时间、版本、有序任务和笔迹 |
| `PUT /api/notes/{id}` | 原子保存 `title`、`body`、`revision`、`tasks`、`strokes`。任务含稳定 `key`、`text`、布尔 `done`。笔迹含 `tool`（`pen` 或 `erase`）和 `points`（0–1 坐标）。返回版本与更新时间，版本冲突返回 409 |
| `DELETE /api/notes/{id}` | 级联删除所属待办，返回 204 |

## 项目结构与部署

| 路径 | 内容 |
| --- | --- |
| `frontend/src/` | 页面、公共组件、双语文案、样式与客户端服务 |
| `frontend/public/assets/` | 本地字体、SVG 和许可证 |
| `frontend/vite.config.ts` | ES2018 / Chrome 80 构建目标 |
| `backend/api/`、`backend/services/` | HTTP API、服务接口与 Mock 注入 |
| `backend/storage/`、`backend/samples/` | SQLite 事务迁移与本地媒体 |
| `data/sp-one.sqlite3` | 运行数据库，首次创建并逐步升级到 v4 |
| `scripts/`、`tests/` | Windows 启动、构建和回归 |
| `deploy/ubuntu/` | ARM 安装脚本、Kiosk 脚本、systemd 和图形自启模板 |

Ubuntu 安装以 Windows 生成的生产前端与实机独立 Python 为输入。安装路径、启用命令和实机检查项见 [Ubuntu 18.04 ARM Kiosk 部署](deploy/ubuntu/README.md)。

## Phase 2 接入

在 Python 入口组装 `backend.services.contracts.Services`，把所需实现传给 `create_app(services=...)`。可以从 `backend/services/mock.py` 中任选适配器继续使用，由接口测试验证 HTTP 行为。

| 扩展接口 | 接入点 |
| --- | --- |
| `AIService` | 实现 `reply(history, language)`，按序迭代文本片段。保持消息角色与 LaTeX 定界符，后端负责 NDJSON 和完整轮次提交 |
| `VoiceService` | 实现 `speak(text, language)` 与 `transcribe(audio, language)`，并在真实音频接入时同步调整 `StudyVoice.tsx` 和 `services/study.ts` 的采集与播放逻辑 |
| `CloudGroupService` | 实现 `join(invitation)` 与云账号授权。云端目录、下载写入和缓存策略可扩展 Resources 数据层 |
| `SystemAdapter` | 实现 `status()` 和 `configure(key, value)`，保持设置键与类型兼容。在 ARM 实机按设备权限接入 Wi-Fi、蓝牙、电池、亮度与音量 |
| `AppRegistry` | 在 `frontend/src/services/apps.ts` 提供 `LearningApp` 注册项，或向 `Apps` 传入注册表。每项提供稳定 ID、双语名称、本地 SVG 和打开动作 |
