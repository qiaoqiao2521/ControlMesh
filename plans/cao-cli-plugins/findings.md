# 现有 CAO 能力与修改位置

## Evidence

- 2026-12-10 本机 `cao --version` 返回 2.5.5。`cao --skill` 输出外部 Agent 的 shell 使用说明。已读回 `cao agent handoff/status/result --help`。其中 `handoff` 可由 CAO 会话外调用，`assign` 要求调用者已在 CAO 终端内。执行类命令需要可访问的 `cao-server`。[命令读回](cli-baseline.json) · [CLI 指南源码](https://github.com/awslabs/cli-agent-orchestrator/blob/26b4ae615c202d9987ebf483a563d3aa0c69a977/src/cli_agent_orchestrator/cli/agent_guide.py) · [上游 CAO 说明](https://awslabs.github.io/cli-agent-orchestrator/docs/intro/)
- 在单次校验进程中设置 `CAO_AGENT_PLUGINS_ENABLED=1`，执行 `cao plugin validate ./agent-plugin/cao --json`。返回码为 0，包名为 `cao`、版本为 2.5.5、`loadable=true`，无校验发现。该版本的 `cao plugin` 管理命令受开关控制，含 `add/list/remove/validate`。这里验证的是包结构，宿主加载属于实施验收。[校验输出](cli-baseline.json) · [宿主插件包](https://github.com/awslabs/cli-agent-orchestrator/tree/26b4ae615c202d9987ebf483a563d3aa0c69a977/agent-plugin/cao) · [管理接口](https://github.com/awslabs/cli-agent-orchestrator/blob/26b4ae615c202d9987ebf483a563d3aa0c69a977/docs/agent-plugins.md)
- 本机 CAO 源码基线为 `ab94581`，含本地 provider 改动。命令组由 `cli/main.py` 内的静态命令表和 Click `_LazyGroup` 发现，`pyproject.toml` 已有的 Python 入口组包括 `cao.plugins` 与 `cao.deciders`。此次核对的版本没有给外部包注册 CLI 子命令的 `cao.commands` 入口。[源码版本与入口组](cli-baseline.json) · [命令表](https://github.com/awslabs/cli-agent-orchestrator/blob/26b4ae615c202d9987ebf483a563d3aa0c69a977/src/cli_agent_orchestrator/cli/main.py) · [包入口声明](https://github.com/awslabs/cli-agent-orchestrator/blob/26b4ae615c202d9987ebf483a563d3aa0c69a977/pyproject.toml)

## 哪些扩展可以直接复用

| 已有能力 | 适用位置 |
| --- | --- |
| Agent Plugins 1.0.0 | 把 CAO 的说明、技能和 MCP 工具交给支持此格式的宿主。随附 `agent-plugin/cao` 由 `scripts/build_agent_plugin.py` 生成。 |
| 服务端事件插件 | 接收会话、终端及消息事件，适合观察和通知。CLI 命令注册与业务派发属于别的入口。 |
| CAO Workflow | 组织步骤，按 run ID 看事件和结果。Python `run_step` 对指定现存终端的复用有限制，原开发返工要用仍存活的终端和定向消息。 |
| 私有 `cao-swarm` 插件 | 已有选角色、组队、读输出和交接设计。现有 AGY 版 `cao_relay_terminal` 在远程模式会返回失败，因此同节点真实接力仍需实测。 |

策略要覆盖“谁接任务、什么时候退回、凭什么验收”，实现需要可调用的代码和可验证的结果。上表中的打包、通知和编排各自已有适用的入口。[服务端事件插件](https://github.com/awslabs/cli-agent-orchestrator/blob/26b4ae615c202d9987ebf483a563d3aa0c69a977/docs/plugins.md) · [Workflow 终端复用限制](https://github.com/awslabs/cli-agent-orchestrator/blob/26b4ae615c202d9987ebf483a563d3aa0c69a977/docs/workflow-scripts-authoring-guide.md#the-reuse_terminal_id-422-trap)

本计划按 SpecMesh v1.1 组织目标、事实与进度，公开命令和拟议命令分别标注。可将整个计划目录交给任意实施者。[SpecMesh 规范](https://github.com/qiaoqiao2521/AgentTraceMesh/blob/ae02ec097cc4519e86c7e8fb305d45cab07e48a7/specmesh/SPEC.md)
