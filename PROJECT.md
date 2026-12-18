# ControlMesh 项目方向

ControlMesh（CM）统一负责跨工具编排。提到 CAO 默认指 CM，底层继续使用 CAO，日常入口为 `cm`，兼容 `cao swarm`，T3 版已退役。保留 ControlMesh 的独立产物验收和显式兼容命令，不再把 T3 当启动依赖。CAO 固定源、首个编排扩展及装卸可追溯到 `integrations/cao/`；运行、权限与会话归 CAO 和经授权 Agent，项目意图归 SpecMesh，独立记忆归 TraceMesh。旧版在 Git 历史可查；本次不迁移服务器或会话。
