# 发现

- 本机共享槽内有 AGY IDE 的 `cao-swarm` 插件，另有 ZCode 打包。IDE 版提供 MCP Apps 控制台并使用本机 CAO。
- 本机 `cao` 返回 2.5.5，默认 9889 未监听。当前远端 ControlMesh 以 T3 Code 0.1.12 为主体，本机旧 checkout 有并行改动。
- 原插件 MCP 握手、工具发现、面板资源读取和连接隔离 CAO 均成功。原插件固定本机路径，默认选择 AGY 和 mcode，并按进程名停止同用户的 CAO。
- T3 0.1.12 支持手动导入项目动作，`previewUrl` 用于桌面版。复用官方 Web，通用 MCP App 保留原面板的批量组队和 worktree 选项。
