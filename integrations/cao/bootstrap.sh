#!/usr/bin/env bash
set -euo pipefail
if [[ $# -ne 1 || -z "$1" ]]; then
  printf 'Usage: bash integrations/cao/bootstrap.sh <new-directory>\n' >&2
  exit 2
fi
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
upstream=https://github.com/awslabs/cli-agent-orchestrator.git
base=26b4ae615c202d9987ebf483a563d3aa0c69a977
command -v git >/dev/null
command -v uv >/dev/null
mkdir -- "$1"
dest=$(cd -- "$1" && pwd)
git init -q "$dest/source"
git -C "$dest/source" fetch --no-tags --depth 1 "$upstream" "$base"
test "$(git -C "$dest/source" rev-parse FETCH_HEAD)" = "$base"
git -C "$dest/source" checkout -q --detach "$base"
git -C "$dest/source" apply --check "$here/0001-controlmesh-cao.patch"
git -C "$dest/source" apply "$here/0001-controlmesh-cao.patch"
uv venv --python 3.11 "$dest/.venv"
uv pip install --python "$dest/.venv/bin/python" "$dest/source" "$dest/source/extensions/cao-swarm"
"$dest/.venv/bin/cao" --version
"$dest/.venv/bin/cm" --help
"$dest/.venv/bin/cao" swarm --help
printf 'Installed in %s/.venv/bin (no service started).\n' "$dest"
