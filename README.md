# Senior-Physics

SP ONE 智能学习音响触控系统 · Phase 1。当前交付 Milestone 5。To-Do 提供任务清单和手写笔记，Apps 显示可扩展的应用列表。首页的 Study 提供物理对话，Resources 提供本机学习资料与媒体预览。点击右上状态栏打开快捷设置。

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
| frontend/public/assets | 本地字体、Lucide SVG 和许可证 |
| frontend/vite.config.ts | Vite 构建目标 ES2018 / Chrome 80 |
| backend/api | 本地 HTTP API |
| backend/services | Python 服务契约、依赖注入和 Mock 实现 |
| backend/samples | 随仓库提供的 PDF、PNG、MP4 和 WAV，通过受控资源接口读取 |
| backend/storage | SQLite 模式版本和事务初始化 |
| data/sp-one.sqlite3 | 自动创建的设置、会话、待办、笔记与资源数据库 |
| scripts、tests、deploy/ubuntu | Windows 启动、验证与 ARM 部署说明 |

首次启动创建数据库并升级至版本 4。已有版本 1、2 或 3 的数据库在事务中升级，保留原有对话、笔记和设置。再次启动保留已有数据。运行目录、依赖缓存、前端构建产物和虚拟环境由 .gitignore 排除。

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
4. **M4 已实现** Resources 合集、离线状态、四类媒体预览和邀请码占位。固定 pdfjs-dist 3.11.174，使用 legacy 构建、本地 worker 和 getDocument 的 isEvalSupported: false 配置，详见 [PDF.js 公告](https://github.com/mozilla/pdf.js/security/advisories/GHSA-wgrm-67xf-hhpq)。
5. **M5 已实现** 多笔记、可编辑任务、归一化手写画布、自动保存和 Apps 双语空状态。画布 Undo 独立记录画笔、擦除与清空操作。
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

## Milestone 4 · Resources

从 Home 进入 Resources，或打开 http://127.0.0.1:8765/#/resources 。页面支持英语和简体中文。Senior Physics 和 My School / Class 01 分别包含 6 条和 2 条资料。点击合集进入详情，可切换每条资料的下载状态。初始已下载的 Mechanics Practice 也可以移除。内置资料一直可用。各合集可引用相同的媒体样本，模拟下载只改变 SQLite 中该条目的离线状态。

| 样本 | 内容与验收操作 |
| --- | --- |
| guide.pdf、practice.pdf | 两份各两页的原创讲义，分别介绍力与运动、牛顿第二定律练习。切换页码并放大、缩小或适应屏幕 |
| forces.png、equilibrium.png | 两张 1200×720 受力图，支持缩放和复位 |
| motion.mp4 | 8 秒 H.264 视频，768×432、24 fps。观察物体以 1 m/s 匀速移动，拖动进度、调节音量或进入全屏 |
| octave.wav | 8 秒单声道 PCM WAV，先播放 220 Hz 再播放 440 Hz，每个音高持续 4 秒。拖动到中点听辨八度音程 |

文件位于 backend/samples，部署时连同 backend 一起复制。日常安装和播放直接使用这些文件。如需重新生成，在项目 .venv 安装 reportlab、Pillow 和 imageio-ffmpeg 后运行 scripts/generate_samples.py。PDF 查看器按需加载，字体嵌入样本 PDF。本地 PDF worker 与查看器取自同一锁定版本。构建时工具会提示 legacy 依赖中含 eval，本应用将 getDocument 的 isEvalSupported 显式设为 false。

| 方法与路径 | 行为 |
| --- | --- |
| GET /api/resources | 返回 collections 与 items。资源含合集 ID、双语标题、类型和 downloaded 状态 |
| PUT /api/resources/{id}/offline | JSON 传入布尔字段 downloaded，返回已保存状态。只允许改变合集条目 |
| GET 或 HEAD /api/resources/{id}/file | 根据整数 ID、离线可用性和允许的文件清单读取本地媒体。支持 Range，合法区间返回 206，超出文件返回 416 |
| POST /api/resources/groups/join | JSON 传入 invitation，调用 CloudGroupService.join。Mock 返回 unavailable，弹窗说明后续接入账号与班级服务 |

更新依赖并执行生产构建后，运行以下命令复验。Chrome 测试使用临时数据库。Resources 测试屏蔽非本地请求，核对同页预览、本地 worker、翻页与缩放、真实音视频拖动、邀请码软键盘与中英文提示。首页截图保存到 .cache/qa/resources.png。

```powershell
pnpm --dir frontend build
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tests/smoke_windows.py
.\.venv\Scripts\python tests/smoke_study.py
.\.venv\Scripts\python tests/smoke_resources.py
```

## Milestone 5 · To-Do 与 Apps

从 Home 进入 To-Do 或访问 /#/todo。首次迁移生成 Study Plan、两条任务和带 N、F、mg 标注的受力图。日期显示最近一次落盘的本地日期。左上 Notes 打开笔记列表，可新建、切换或确认删除整条笔记；详情底栏 Home 直接返回首页。重新进入后优先打开上次查看的笔记。

- 点击标题、任务或正文直接编辑并唤起公共软键盘。删除某项后，Restore 可恢复最近删除的任务及其勾选状态。
- Pen 支持手指、触控笔和鼠标。Erase 按轨迹局部擦除。画布在每个视口使用相同的 7:5 绘图区，笔迹保存为 0–1 归一化坐标。Undo 可在当前工作区撤销最近 50 次画笔、擦除或清空操作；切换笔记或刷新会结束该撤销历史。
- 编辑后约 350 ms 开始自动保存。同一笔记的写入顺序执行，后续编辑随下一次写入落盘。离开前刷写；保存失败时保留当前内容，显示失败状态和 Retry。刷新时使用当前标签页的临时草稿恢复待提交内容。并发版本冲突可选择载入已保存版本，放弃本地编辑前需确认。

| 方法与路径 | 行为 |
| --- | --- |
| GET /api/notes | 按更新时间列出笔记摘要 |
| POST /api/notes | JSON 含 title，创建空笔记，返回 201 和完整笔记 |
| GET /api/notes/{id} | 返回 title、body、updated_at、revision、有序 tasks 与 strokes |
| PUT /api/notes/{id} | 一次事务保存 title、body、revision、tasks、strokes。任务按稳定 key 增删改并按数组顺序排列，done 必须是布尔值。每条笔迹含 tool（pen/erase）和非空 points 坐标数组。返回新 revision、updated_at；无效数据返回 400，过期版本的冲突修改返回 409 |
| DELETE /api/notes/{id} | 删除笔记及关联任务，返回 204 |

Apps 位于 /#/apps，注册表默认空，显示四宫格和 No apps yet / 暂无应用。frontend/src/services/apps.ts 定义 AppRegistry 与 LearningApp 类型，注册项提供稳定 id、双语名称、本地图标和打开动作，Apps 负责渲染可点击入口。

Windows 生产构建及完整回归：

```powershell
pnpm --dir frontend build
.\.venv\Scripts\python -m unittest discover -s tests -v
.\.venv\Scripts\python tests/smoke_windows.py
.\.venv\Scripts\python tests/smoke_study.py
.\.venv\Scripts\python tests/smoke_resources.py
.\.venv\Scripts\python tests/smoke_todo_apps.py
```

M5 Chrome 验收使用独立临时数据库并屏蔽外部请求，覆盖四种视口、画布像素与存储坐标、多步撤销、任务恢复、软键盘、注入保存失败与重试、刷新及服务重启。设计稿比例截图位于 .cache/qa/todo.png 和 .cache/qa/apps.png。
