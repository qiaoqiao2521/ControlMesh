# ControlMesh CAO 蜂群

把 AGY 的 CAO 蜂群面板接到通用 MCP。选择本机 CAO 已有的 Profile，按顺序组队，为每位成员建 Git worktree，查看、发指令或关闭指定终端。首条任务在全组启动后发给首位成员。组队中途失败时，会返回已启动的成员供检查。

## 在 ControlMesh 中使用

在运行 T3 的机器安装 AWS Labs CLI Agent Orchestrator，并确保 [cao-server](https://awslabs.github.io/cli-agent-orchestrator/docs/intro/) 在 PATH。当前以 CAO 2.5.5 验证。

在 T3 的项目动作菜单中导入并运行 **Open CAO Dashboard**。动作定义在仓库的 `t3.json`，运行时复用已在线的 CAO，或在该 T3 终端前台启动官方服务。等终端显示服务启动后，用桌面版的预览按钮，或在浏览器打开本机 CAO 控制台。远程 T3 的地址属于服务器，从客户端浏览器访问时需要转发这个 loopback 端口。 [项目动作](https://github.com/qiaoqiao2521/ControlMesh/blob/main/t3.json) · [CAO 控制台](http://127.0.0.1:9889/)

## 在 AGY IDE 或其他 MCP 宿主中使用

源码检出后先构建面板。已含 UI 的分发包可以跳过构建。

```sh
npm --prefix plugins/cao-swarm/ui ci
npm --prefix plugins/cao-swarm/ui run build
```

AGY 可用插件菜单从本地安装，CLI 等效命令如下。随后打开 **ControlMesh CAO** 面板，或调用 `open_controlmesh_cao`。

```sh
agy plugin install /absolute/path/to/cao-swarm
```

通用 stdio MCP 宿主可登记以下服务器。替换成解包或检出后的绝对路径。支持 MCP Apps 的宿主可渲染面板。其他宿主也可通过工具读取状态和输出、创建团队或发送指令，关闭会话可在面板或 CAO 官方 Web 控制台操作。

```json
{
  "mcpServers": {
    "controlmesh-cao-swarm": {
      "command": "uv",
      "args": ["run", "--no-project", "--script", "/absolute/path/to/cao-swarm/server.py"]
    }
  }
}
```

MCP 进程使用 Python 3.11+ 和 PATH 上的 `uv`。先通过 T3 动作或前台 `cao-server --host 127.0.0.1 --port 9889` 启动服务。自定义端口时，为 CAO 和 MCP 进程设置同一个 `CAO_API_PORT`。使用 CAO 本机 Token 模式时，从宿主环境传入 `CAO_AUTH_LOCAL_TOKEN`。CAO 保留 Profile、provider 登录、工作区与会话状态；T3 仍管理其原生聊天。
