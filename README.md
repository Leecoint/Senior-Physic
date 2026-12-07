# Senior-Physics

SP ONE 智能学习音响触控系统 · Phase 1。当前交付 Milestone 1。启动后显示带白框的 Senior Physics 标识、SP ONE 和本地服务连接状态。

## Windows 10 安装与运行

开发环境使用 Python 3.12、Node 24、pnpm 11.25.0 和 Chrome 或 Edge。从仓库根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

打开 http://127.0.0.1:8765/ ，Ctrl+C 停止服务。首次安装需要可访问包源。安装构建后，启动只需项目内 Python 环境与本机浏览器。开发时可另开终端运行 `pnpm --dir frontend dev`，Vite 将 /api 转发到本地 Flask。

## 目录与运行数据

| 路径 | 用途 |
| --- | --- |
| frontend/src | React 18、TypeScript、Logo 组件和公共样式 |
| frontend/public/assets | 本地字体、Lucide SVG 和许可证。样本媒体在 M4 加入 |
| frontend/vite.config.ts | Vite 构建目标 ES2018 / Chrome 80 |
| backend/api | 本地 HTTP API |
| backend/services | Python 服务契约、依赖注入和 Mock 实现 |
| backend/storage | SQLite 模式版本和事务初始化 |
| data/sp-one.sqlite3 | 自动创建的设置、会话、待办、笔记与资源数据库 |
| scripts、tests、deploy/ubuntu | Windows 启动、验证与 ARM 部署说明 |

首次启动建立版本 1 的表和设备设置。再次启动保留已有数据。运行目录、依赖缓存、前端构建产物和虚拟环境由 .gitignore 排除。

## 预留接口

通过 `create_app(services=...)` 注入实现。默认使用本地 Mock。

| 契约 | 调用与结果 |
| --- | --- |
| AIService | reply(history, language) 迭代返回文本片段，可携带 LaTeX |
| VoiceService | speak(text, language) 返回模拟播放描述，transcribe(audio, language) 返回示例文本 |
| CloudGroupService | join(invitation) 返回加入结果，Mock 返回 unavailable |
| SystemAdapter | status() 读取设备快照，configure(key, value) 校验并保存设置 |

`GET /api/health` 检查数据库模式，`GET /api/system` 读取状态，`PATCH /api/system/<key>` 接受 JSON 对象，如 `{"value":"zh-CN"}`。服务仅监听环回地址。

## 里程碑与验证

1. **M1 已实现** 工程骨架、离线字体与图标、SQLite 初始化、四个服务接口和本地启动。
2. M2 公共导航、Home、快捷设置、双语与基础离线拼音候选。
3. M3 Study、对话历史、公式、语音交互。
4. M4 Resources、真实媒体和应用内预览。锁定 pdfjs-dist 3.11.174，使用 legacy 构建和本地 worker。接入时须在 getDocument 设置 isEvalSupported 为 false，详见 [PDF.js 公告](https://github.com/mozilla/pdf.js/security/advisories/GHSA-wgrm-67xf-hhpq)。
5. M5 To-Do 与 Apps。画布 Undo 独立记录画笔、擦除与清空操作。
6. M6 多尺寸、断网、重启和 Kiosk 集成验收。

运行 `.\.venv\Scripts\python -m unittest discover -s tests -v` 验证设置与 Mock，运行 `pnpm --dir frontend build` 验证类型和打包。各阶段通过验证后更新本文件并本地提交。

部署方式与 ARM 实机待核查项目见 [Ubuntu Kiosk 部署说明](deploy/ubuntu/README.md)。

Windows 10 本机验收通过 TypeScript 检查、生产构建、两项后端测试和 Chrome 浏览器测试。构建后运行 `.\.venv\Scripts\python tests\smoke_windows.py` 可在临时数据库和独立浏览器配置中复验中文状态及全部静态文件。
