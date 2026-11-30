# xiaoyu-console (Antigravity Sidecar UI Plugin)

> 一个轻量的 **Antigravity 右侧边栏（Aux Pane）Sidecar 插件**，将本地陪伴机器人控制台（默认 `http://127.0.0.1:8081`，也可通过环境变量指向 AstrBot WebUI `http://127.0.0.1:6185` 等任意本地 Web 面板）无缝嵌入 Antigravity 侧边栏。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 功能特性

- **零额外依赖**：纯 Python 标准库（`http.server` + `urllib.request`）实现反向代理，启动极快；
- **优雅离线兜底**：当本地机器人服务尚未启动时，自动展示友好的暗色离线等待页并每 5 秒自动重连；
- **灵活上游地址**：默认代理 `http://127.0.0.1:8081`，可通过环境变量 `XIAOYU_DASHBOARD_UPSTREAM` 自由切换为 AstrBot WebUI（`http://127.0.0.1:6185`）或其他本地控制台。

## 目录结构

```text
xiaoyu-console/
├── plugin.json
├── README.md
├── CHANGELOG.md
├── LICENSE
└── sidecars/
    └── dashboard/
        ├── sidecar.json
        └── proxy_server.py
```

## 安装方法

1. 将本仓库下载或克隆到 Antigravity 全局插件目录：
   - Windows：`%USERPROFILE%\.gemini\config\plugins\xiaoyu-console`
   - macOS / Linux：`~/.gemini/config/plugins/xiaoyu-console`
2. 确保系统 PATH 中存在 `python`（或按需在 `sidecars/dashboard/sidecar.json` 中修改 `command` 为你的 Python 路径）；
3. 在 Antigravity 插件管理中启用 **夕小语控制台**，即可在右侧边栏一键打开面板。

## License

[MIT](LICENSE)
