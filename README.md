# Senior-Physics

SP ONE 智能学习音响触控系统 · Phase 1。当前交付 Milestone 3。启动后进入 Home，点击 Study 进入物理学习对话。点击右上状态栏打开快捷设置。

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
| frontend/src | React 18、TypeScript、页面、公共组件、系统设置客户端、双语文案与离线拼音词库 |
| frontend/public/assets | 本地字体、Lucide SVG 和许可证。样本媒体在 M4 加入 |
| frontend/vite.config.ts | Vite 构建目标 ES2018 / Chrome 80 |
| backend/api | 本地 HTTP API |
| backend/services | Python 服务契约、依赖注入和 Mock 实现 |
| backend/storage | SQLite 模式版本和事务初始化 |
| data/sp-one.sqlite3 | 自动创建的设置、会话、待办、笔记与资源数据库 |
| scripts、tests、deploy/ubuntu | Windows 启动、验证与 ARM 部署说明 |

首次启动创建数据库并升级至版本 2。已有版本 1 数据库在事务中升级，保留原有对话、笔记和设置。再次启动保留已有数据。运行目录、依赖缓存、前端构建产物和虚拟环境由 .gitignore 排除。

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
2. **M2 已实现** 五页路由、秒级时钟、本地化日期、快捷设置与全局软键盘。思源宋体 SC 的常规与粗体均从本地加载。
3. **M3 已实现** Study 会话管理、流式物理问答、本地 KaTeX、朗读和按住说话。
4. M4 Resources、真实媒体和应用内预览。锁定 pdfjs-dist 3.11.174，使用 legacy 构建和本地 worker。接入时须在 getDocument 设置 isEvalSupported 为 false，详见 [PDF.js 公告](https://github.com/mozilla/pdf.js/security/advisories/GHSA-wgrm-67xf-hhpq)。
5. M5 To-Do 与 Apps。画布 Undo 独立记录画笔、擦除与清空操作。
6. M6 多尺寸、断网、重启和 Kiosk 集成验收。

运行 `.\.venv\Scripts\python -m unittest discover -s tests -v` 验证设置与 Mock，运行 `pnpm --dir frontend build` 验证类型和打包。各阶段通过验证后更新本文件并本地提交。

部署方式与 ARM 实机待核查项目见 [Ubuntu Kiosk 部署说明](deploy/ubuntu/README.md)。

## Milestone 2 操作与验收

- 首页入口支持直接访问（如 `/#/study`）、刷新和浏览器前进后退。四个子页共用返回首页、居中标题和右侧操作预留位。
- 点右上角任一状态图标打开快捷设置。开关、已选网络/外设、音量、亮度、语言保存到 SQLite。关闭无线开关会记住上次选择。亮度 0 对应 28% 画面亮度，仍可操作。全屏使用浏览器当前会话状态。
- 在面板的「试用键盘」中输入。键盘顶部有输入预览。选择「中 / EN」切换输入方式，输入 `wuli` 并点「物理」上屏。输入 `ni` 后点右箭头查看下一页。字母大小写、数字符号、选区替换、退格和换行可与物理键盘混用。此处的试输入内容仅保留在打开的面板中。
- 业务页面可以直接复用原生文本输入框或 textarea。组件会监听焦点，在光标或选区处插入内容，并触发 input 事件。词库位于 `frontend/src/i18n/pinyin.ts`。

安装浏览器测试专用依赖，重新构建后从仓库根目录运行：

```powershell
.\.venv\Scripts\python -m pip install --cache-dir .cache/pip -r tests/requirements-browser.txt
pnpm --dir frontend build
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tests/smoke_windows.py
```

浏览器测试使用本机 Chrome、临时数据库和本地端口。覆盖 1280×720、1280×800、1920×1080 和 1800×900 的首页布局，以及时钟、导航、设置、全屏、中英文输入、刷新与服务重启。测试截图保存在 `.cache/qa/home.png`。

## Milestone 3 · Study

从首页点击 Study，或打开 http://127.0.0.1:8765/#/study 。首次升级会加入 Newton's laws 和 Friction 示例。选择「新建对话」进入空会话，输入问题后用箭头或软键盘 Enter 发送。可试问 “What is kinetic energy?” 或「滑动摩擦力怎么算？」。首问生成标题。垃圾桶删除会话和所属消息，浏览器记住当前选中的会话。

KaTeX 0.16.28 的样式和数学字体随 Vite 产物部署。支持 `\(...\)`、`$...$`、`\[...\]` 和 `$$...$$`。流式片段通过本地 HTTP 逐段显示，成功完成后将整轮问答和标题一次提交。离开会话会中止当前客户端请求，历史中保留已经提交的完整轮次。

按住话筒并在按钮内松开，会提交模拟音频并把识别文本填入输入框，可编辑后发送。移出按钮再松开会取消。朗读使用 VoiceService 的回复和匹配语言的浏览器本地语音，缺少语音时提供可停止的模拟朗读状态。

| 方法与路径 | 请求与结果 |
| --- | --- |
| GET /api/study/chats | 按新到旧列出 id、title |
| POST /api/study/chats | 创建空会话，返回 201 及其 id、title |
| GET /api/study/chats/{id} | 按发送顺序返回 role、content |
| DELETE /api/study/chats/{id} | 级联删除，返回 204 |
| POST /api/study/chats/{id}/reply | JSON 包含 text、language。逐行读取 application/x-ndjson 的 delta 字段；done 和 title 表示已提交，error 表示失败 |
| POST /api/study/voice/speak | JSON 包含 text、language，返回播放描述 |
| POST /api/study/voice/transcribe?language=en | 请求体为音频字节，返回 text。language 可选 en 或 zh-CN |

按上述 Windows 安装步骤更新依赖并构建，再运行后端测试和两组浏览器验收：

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tests/smoke_windows.py
.\.venv\Scripts\python tests/smoke_study.py
```

Study 浏览器测试屏蔽非本地资源请求，使用临时 SQLite 库验证历史切换、删除、四种公式定界符、异常公式回退、虚拟 Enter、触摸发送、逐段输出、朗读开关、录音松开与移出取消，以及重启恢复。设计稿尺寸的截图写入 `.cache/qa/study.png`。
