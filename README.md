# ControlMesh · 跨 Agent 任务闭环

**把一次任务的开发、复验、返工与交付放在同一个任务号下。**

ControlMesh（CM）面向使用 CLI Agent 进行多阶段开发的个人及团队。它基于固定版本的 [AWS Labs CAO](https://github.com/awslabs/cli-agent-orchestrator)，通过独立 `cao-swarm` 扩展保存任务、角色、候选提交与验收证据。发起者可以换工具，验收仍可对准同一份结果。

[看实际演示](#30-秒看懂一次验收) · [快速开始](#快速开始) · [架构](docs/ARCHITECTURE.md) · [开发验证](docs/developer_quickstart.md)

## 30 秒看懂一次验收

一个很小的例子：要求 `count([])` 返回 `0`。初版代码虽然执行完了，但返回 `1`；修正后必须重新检查，不能沿用旧报告。

| 观察到的事实 | 初版 R1 | 修正版 R2 |
| --- | --- | --- |
| 实际验收命令 | `python3 -B check.py` | `python3 -B check.py` |
| 产物 `count.py` 存在 | 是 | 是 |
| 独立检查退出码 | 1 | 0 |
| CM 验收状态 | `needs_repair` | `verified` |
| 下一步建议 | `repair` | `deliver` |

以上为本仓库 `controlmesh verify` 在独立合成 Git 仓库上的实跑结果，不调用模型也不启动服务。见[完整复现与证据边界](docs/demo.md)。

## 用同一个任务接回开发和验收

```mermaid
flowchart LR
    A[明确任务与验收命令] --> B[CAO 分派角色]
    B --> C[开发提交候选]
    C --> D[独立工作树检查]
    D -->|失败退回原开发| C
    D -->|通过| E[所需审核与收工判断]
    E --> F[回读验收结果]
```

这是 `cao-swarm` 工作流的职责示意，不是实时界面截图。

- **可接续**：`start/status/result` 用稳定任务号关联原始要求、进度和结果。
- **不把执行当验收**：开发提交候选后，为本轮在独立工作树运行明确检查；失败交回原开发，旧轮次不代替新候选。
- **有证据才收工**：测试、已配置的审查角色、产物和最终判断均有边界。只有 `result` 的 `accepted=true` 才代表本任务已验收。
- **已有项目也能使用**：无需重跑生成任务，独立 `controlmesh verify` 可检查现有产物及可选远端交付证明。

## 快速开始

### 1. 仅检查已有成果（无需 CAO、模型或服务）

Linux、Git、Python 3.11+。在本仓库源码目录运行：

```bash
python3 -B -S -m controlmesh verify --help
```

[十几行可复现的前后对照](docs/demo.md#独立验收复现)展示从错误结果到修正版的真实验收。独立检查只覆盖给定的命令、产物和源码观察；是否满足完整业务目标仍由操作者确认。

### 2. 安装并使用 CAO 编排

另需 `uv`；正式派发还要 `tmux`、CAO 服务和相应 Agent 的独立授权。选择一个**尚不存在**的隔离目录：

```bash
bash integrations/cao/bootstrap.sh /absolute/path/controlmesh-cao
export PATH="/absolute/path/controlmesh-cao/.venv/bin:$PATH"
cao --version
cao swarm --help
```

引导器检出固定上游源码，再应用本仓库的可审阅补丁；安装不启动服务、不登录、不部署。`cao swarm` 使用扩展提供的命令，扩展内的 `cm` 是其短入口。原 ControlMesh Python 包仍单独提供 `controlmesh verify`、`cm-verify`、`cm run` 和 `cm workflow` 等入口；不要在同一个环境混装而混淆 `cm` 的含义。

实际任务的 JSON 格式、角色和权限，见[安装与验收](docs/installation.md)。本轮 CAO 2.5.5 和 `cao swarm --help` 已实装验证；原生两轮夹具因隔离环境限制未完成，见[运行边界与复现命令](docs/demo.md#本轮实际运行边界)。

## 项目边界

- CAO 拥有服务、会话、终端和原生分派；CM 提供独立任务策略和产物验收，不重造模型平台。
- [SpecMesh](https://github.com/qiaoqiao2521/specmesh) 管项目意图和交接；[AgentTraceMesh](https://github.com/qiaoqiao2521/AgentTraceMesh) 管独立历史与记忆。
- 不自动部署、登录、获取额外权限或迁移既有会话；T3 已退役，旧版见 [Git 历史](https://github.com/qiaoqiao2521/ControlMesh/tree/64e01e41d981c4931a12c052a61e72b25292449f)。

CAO 上游及其补丁遵循上游 Apache-2.0；本仓库其余代码仍按原 [MIT 许可证](LICENSE)。
