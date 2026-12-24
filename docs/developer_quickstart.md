# 开发入口

先读 [AGENTS.md](../AGENTS.md)、[PROJECT.md](../PROJECT.md) 和有关任务记录，再读拥有行为的模块。

| 行为 | 实现 | 检查 |
| --- | --- | --- |
| 固定 CAO 源码与独立策略 | [`integrations/cao`](../integrations/cao/README.md) | `bash integrations/cao/bootstrap.sh /new/isolated/path` |
| CAO 命令转发 | `controlmesh/__main__.py` | `tests/test_packaging.py` |
| 独立产物与远端验收 | `controlmesh/verify.py` | `tests/test_verify.py` |
| 安装后的命令 | `pyproject.toml` | `scripts/check_package.py` |
| 兼容外部命令执行 | `controlmesh/execution.py` | `tests/execution/` |
| 可选 SpecMesh 交接 | `controlmesh/workflow.py` | `tests/workflow/` |
| 可选跨仓引用同步 | `controlmesh/closeout.py` | `tests/test_closeout.py` |

按改动范围选择检查，沿用 CI 的固定依赖：

```sh
uv sync --frozen --extra dev
uv run --frozen ruff check .
uv run --frozen pytest -q tests
uv build
python3 scripts/check_package.py
```

无需外部依赖的独立验证：

```sh
python3 -B -S -m unittest tests.test_verify -v
python3 -B -S -m unittest discover -s tests/execution -v
```

原生 CAO 工作流的夹具在引导脚本生成的源码树，见[真实演示](demo.md#原生-cao-两轮夹具)。它用独立临时 Git 仓库和服务，不调用付费模型，不验证模型能力或生产部署。安装过程需要网络与依赖；不要把安装命令通过等同业务验收。

SpecMesh 接口测试需要 `CM_SPECMESH_TEST_ROOT` 指向明确的独立 checkout；未配置的跳过不能称为真实接口验通。当前 CI 固定该独立来源。

记忆源码、测试和宿主插件由 [AgentTraceMesh](https://github.com/qiaoqiao2521/AgentTraceMesh/blob/main/docs/memory-plugin.md) 独立维护；CM 不保留记忆测试任务、`context` 代理、注入参数或回执转发。旧源码按需从[退役索引](retired-components.md)读取。
