# Ubuntu 18.04 ARM Kiosk 部署

Windows 10 验收覆盖本地应用和完整重启恢复。Ubuntu 文件提供目标路径与启动配置。ARM 架构、板卡镜像权限、浏览器版本和媒体解码能力需在实机确认。

## 准备发布包

1. 在开发机通过 `pnpm --dir frontend build` 生成生产前端。将 `frontend/dist/`、整个 `backend/`（含 `storage/schema.sql` 与 `samples/`）和整个 `deploy/ubuntu/` 按原目录结构复制到设备的 `/opt/sp-one/`。这些文件由管理员维护并允许服务账号和图形用户读取。
2. 在设备上记录 `uname -m`、`dpkg --print-architecture`、`ldd --version`。使用与实机架构和 glibc 2.27 兼容的独立 Python 3.12，确认解释器可导入 `sqlite3`、`ssl`、`venv`。保留系统 Python。Windows 虚拟环境仅在 Windows 使用。
3. 离线安装时，在与设备架构、Python 和 glibc 匹配的环境准备 `backend/requirements.txt` 的全部 wheel，包括适合该设备的 MarkupSafe。把它们放在设备本地目录（例如 `/media/release/wheels`）。脚本在给定 `WHEELHOUSE` 时仅使用该目录。在线安装时可以省略此变量。

## 安装并启用后台服务

首次安装创建一个专用低权限服务账号，随后运行：

```sh
sudo useradd --system --user-group --no-create-home --shell /usr/sbin/nologin spone
cd /opt/sp-one
sudo chmod 0755 deploy/ubuntu/setup.sh deploy/ubuntu/start-kiosk.sh
sudo env PYTHON=/opt/python3.12/bin/python3.12 WHEELHOUSE=/media/release/wheels ./deploy/ubuntu/setup.sh
sudo install -m 0644 deploy/ubuntu/sp-one-backend.service /etc/systemd/system/sp-one-backend.service
sudo systemctl daemon-reload
sudo systemctl enable --now sp-one-backend.service
systemctl status sp-one-backend.service
curl --noproxy '*' http://127.0.0.1:8765/api/health
```

`setup.sh` 检查 ARM 架构、建立项目 `.venv`、安装固定依赖、设置 `data/` 权限，并以实际服务用户在临时数据库上探测初始化和首页读取。服务仅监听 `127.0.0.1:8765`，预期健康响应为 `{"schema":4,"status":"ok"}`。诊断用 `journalctl -u sp-one-backend.service -b`。升级前停服务并备份 `/opt/sp-one/data/`，替换程序时保留数据目录与归属，完成后再启动服务。

## 启用图形会话自启动

安装匹配镜像的 Chromium，在普通用户的图形会话中运行下列命令。由设备管理员在镜像中为此用户配置开机自动登录。

```sh
AUTOSTART_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
install -d "$AUTOSTART_DIR"
install -m 0644 /opt/sp-one/deploy/ubuntu/sp-one-kiosk.desktop "$AUTOSTART_DIR/sp-one-kiosk.desktop"
# 可在图形终端先手工启动，再登出重进验证 autostart
/opt/sp-one/deploy/ubuntu/start-kiosk.sh
```

入口以图形登录用户运行。脚本依次查找 `chromium-browser`、`chromium`、`google-chrome`，仅在健康接口就绪后启动 Kiosk。浏览器使用专用配置目录 `${XDG_CONFIG_HOME:-$HOME/.config}/sp-one/chromium`，关闭首次运行和翻译提示。调试时可用 Alt+F4 退出窗口。需要禁用自启时，删除对应用户的自启条目。无人操作开机进入 Kiosk 还依赖系统镜像的图形会话与自动登录配置。

## Windows 静态检查

- 使用 Git Bash 的 `bash -n` 检查两个脚本，使用 Python 解析两个内嵌探针和配置模板，核对行尾、执行路径及服务数据目录。
- Windows Chrome 运行的是本地生产构建。systemd、图形自动登录、目标 Chromium 启动参数及 ARM Python 环境均列入以下实机验收。

## ARM 实机验收

- [ ] 记录板卡、arm64/armv7、镜像版本、glibc、浏览器版本及桌面会话。
- [ ] 用独立 Python 和对应 wheel 重建 `.venv`，探针确认服务账号可写 SQLite，验证重装与应用升级保留数据。
- [ ] 从冷启动验证 systemd 自动拉起、图形自动登录和全屏启动。延迟后端时核对健康轮询，验证服务异常退出后 systemd 恢复。
- [ ] 禁用外部网络，检查五页、双语字体、LaTeX、PDF 翻页缩放、H.264 视频与 WAV 播放和拖动。Vite 的 ES2018 / Chrome 80 构建目标作为兼容基线，实机版本及编解码支持须实测。
- [ ] 检查触摸校准、虚拟键盘与拼音、触笔和长按语音交互，并核对设备音频输出和麦克风权限。
- [ ] 正常保存后冷重启，核对设置、Study 会话、资料下载状态、待办与笔迹恢复。
