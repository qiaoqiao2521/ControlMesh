# ControlMesh · CAO 工作区

ControlMesh 的当前执行入口是 **CAO（CLI Agent Orchestrator）**，首个编排扩展是 `cao swarm`。T3 版已退役，不再是默认入口，也不再作为本仓库的运行或验收目标。旧版保留在 [Git 历史](https://github.com/qiaoqiao2521/ControlMesh/tree/64e01e41d981c4931a12c052a61e72b25292449f)，未改写历史或迁移任何既有会话。

## 安装

需要 Git、uv、Python 3.11+；运行 CAO 服务和角色另需 tmux 及相应 Agent 的独立授权。选择一个**尚不存在**且空间足够的目录：

```bash
bash integrations/cao/bootstrap.sh /absolute/path/controlmesh-cao
export PATH="/absolute/path/controlmesh-cao/.venv/bin:$PATH"
cao --version
cao swarm --help
```

引导器检出 [AWS Labs CAO](https://github.com/awslabs/cli-agent-orchestrator) 固定上游提交，再应用本仓库里的可审阅源码补丁。它只安装隔离环境，不启动服务、不登录、不部署。现有 ControlMesh Python 包的 `cm cao …` 原样转发到这个 `cao`；`cm verify`、`cm workflow` 等兼容入口继续保留。

进一步操作见 [安装与验收](docs/installation.md)。CAO 上游及其补丁遵循上游 Apache-2.0，其他 ControlMesh 代码仍按本仓库原许可证。
