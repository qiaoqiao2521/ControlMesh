# 当前架构

- CAO 负责服务、角色、会话、终端和原生分派。调用方可以是普通 shell 或任意获授权 Agent。
- `cao.commands` 在同一环境按需发现和加载独立 `cao-swarm` 扩展。策略以任务和候选提交为边界，失败退回原开发，旧报告不能验收新提交。
- ControlMesh 的 `cm` 默认显示 CAO 入口，`cm cao` 透传原生调用，`cm verify` 独立核验已有产物。项目意图由 SpecMesh 管理，AgentTraceMesh 独立维护历史与记忆。
- T3 已退役；历史状态不自动导入，部署节点与账号不随代码变动。
