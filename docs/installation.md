# CAO 安装与验收

见 [启动命令](../README.md#2-安装并使用-cao-编排)。隔离目录建立后，把其 `.venv/bin` 放进 PATH。要独立复用已安装的 CAO，可以给 `cm` 设置 `CONTROL_MESH_CAO_BIN` 为可执行文件的绝对路径。

```bash
cao --skill
cao swarm --help
cao-server --help
```

实际派发前，在获授权节点分别配置 CAO 服务和角色，任务与结果由 `cao swarm start/status/result --json` 访问。执行示例、状态、退出码、回执与原生权限边界见安装目录的 `source/extensions/cao-swarm/README.md`。不要向任务参数或测试输出写入凭据。引导脚本只是安装，不自动登录或执行任务。

`cao-swarm` 扩展同时安装 `cm` 短入口。另一个独立 ControlMesh Python 包保留 `controlmesh verify`、`controlmesh run`、`controlmesh workflow`、`controlmesh closeout`（以及该包自身的 `cm` 入口）；请在不同环境使用，避免入口重名。T3 本地历史仍可从原版 Git 提交自行恢复，本仓库不再提供启动它的路径。
