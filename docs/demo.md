# 演示：从错误候选到独立验证通过

这不是模型能力展示，而是给首次访问者看清 ControlMesh 如何把“程序运行完了”和“结果有验收证据”分开。

## 独立验收复现

需要 Linux、Git、Python 3.11+。在本仓库源码根目录运行下列命令，创建新临时目录，不读取用户项目或会话：

```sh
set -eu
D=$(mktemp -d)
mkdir -p "$D/toy" "$D/reports"
git -C "$D/toy" init -qb main
git -C "$D/toy" config user.name 'Demonstration'
git -C "$D/toy" config user.email 'demo@example.invalid'

cat > "$D/toy/count.py" <<'PY'
def count(xs):
    return len(xs) or 1
PY
cat > "$D/toy/check.py" <<'PY'
from count import count
assert count([]) == 0, "empty list should count zero"
print("empty count verified")
PY
git -C "$D/toy" add .
git -C "$D/toy" commit -qm 'R1; incorrect empty count'

rc=0
python3 -B -S -m controlmesh verify --cwd "$D/toy" \
  --report "$D/reports/r1.json" --verify 'python3 -B check.py' \
  --artifact count.py || rc=$?
test "$rc" = 1

cat > "$D/toy/count.py" <<'PY'
def count(xs):
    return len(xs)
PY
git -C "$D/toy" add count.py
git -C "$D/toy" commit -qm 'R2; correct empty count'
python3 -B -S -m controlmesh verify --cwd "$D/toy" \
  --report "$D/reports/r2.json" --verify 'python3 -B check.py' \
  --artifact count.py
```

读回两次实际报告中的状态、检查、源码和产物字段：

```sh
python3 - "$D/reports" <<'PY'
import json, pathlib, sys
for report in sorted(pathlib.Path(sys.argv[1]).glob('*.json')):
    d = json.loads(report.read_text())
    print(report.stem, json.dumps({
        'status': d['status'],
        'check': d['verification'][0]['state'],
        'commit': d['source']['after']['head'][:12],
        'source_unchanged': d['source']['unchanged_during_verification'],
        'artifact_exists': d['artifacts'][0]['exists'],
    }))
PY
```

## 实际结果（12 月 25 日复测）

在独立 Linux/Python 3.12.16 环境，基于 ControlMesh 源码提交 `9b584a13416c33634237f5e155ed110398530bd5` 执行以上同等命令，实际报告读回的核心字段如下（路径、日志省略；这些是字段摘要而非完整日志）：

| 合成候选 | Git SHA（缩写） | 状态 | 检查 | 源码稳定 | 产物存在 |
| --- | --- | --- | --- | --- | --- |
| R1 | `0ec70a66caa6` | `needs_repair` | `failed` | true | true |
| R2 | `b580e5374ea1` | `verified` | `succeeded` | true | true |

首次退出码 1；修正版退出码 0。另执行 `python3 -B -S -m unittest tests.test_verify -q`，28 个测试通过。验收没有调用模型，没有推送，没有自动接管任何已有项目。复现时 Git 提交时间不同，SHA 会变化。

## 原生 CAO 两轮夹具

若想看实际任务号、两轮候选提交与原生消息通道，在[安装好独立 CAO 环境](installation.md)后运行固定补丁携带的既有验收脚本。需要 tmux；不要在真实 CAO 终端中运行。

```sh
cd /absolute/path/controlmesh-cao/source
../.venv/bin/python extensions/cao-swarm/examples/acceptance.py \
  --output "$(mktemp -d)"
../.venv/bin/python extensions/cao-swarm/examples/acceptance.py \
  --bound-workers --output "$(mktemp -d)"
```

脚本创建独立 CAO 本机服务和 tmux 状态，使用 `mock_cli` 确定性工人，不调用 LLM 或生产节点。测试设计包括同请求去重、R1 错误回传、拒绝过期候选、R2 验收、MCP 原生读回和带绑定终端的同组 inbox。

### 本轮实际运行边界

固定 CAO 提交 `26b4ae615c202d9987ebf483a563d3aa0c69a977` 已成功检出、应用补丁，并在独立环境用已安装的 Python 3.12.16 构建、安装 CAO 和扩展（默认引导下载 Python 3.11 时网络超时，改用满足上游 `>=3.11` 的 3.12）。原始命令实际返回：

```text
$ cao --version
cao, version 2.5.5
$ cao swarm --help
Usage: cao swarm [OPTIONS] COMMAND [ARGS]...

  ControlMesh (CM). Dispatch on the execution node. Alias: cao swarm.
```

帮助实际列出 `check`、`claim`、`close`、`poll`、`reconcile`、`result`、`review`、`start`、`status`、`submit`，`cm --help` 也成功加载相同扩展。运行原生夹具时，隔离服务启动、`/health` 和 `/sessions` 均返回 HTTP 200，但当前隔离环境拒绝 tmux Unix socket，`POST /sessions` 返回 HTTP 500；任务回执为 `partial`、`accepted=false`、退出码 4，未派发成功，服务正常退出。此处没有取得真实两轮原生会话闭环的证据，不能将安装和帮助输出等同于原生闭环或模型能力验证。另运行既有的 `extensions/cao-swarm/tests/test_strategy.py`（关闭可选覆盖率参数，未安装异步插件），57 个确定性策略测试通过；它们不代表真实终端测试。

如需真实模型评估，下一步在已获授权环境替换为明确允许的角色与真实任务，保留原始任务、候选、结果和实际业务验收，不将夹具结果冒充真实 Agent 能力。
