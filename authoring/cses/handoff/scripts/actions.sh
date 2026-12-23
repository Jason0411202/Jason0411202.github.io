#!/bin/bash
# 用法：bash handoff/scripts/actions.sh [查詢次數]  列出 main 最新 commit 的部署結果，未完成時每 5 秒再查一次。
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); W=$(cd "$H/../.." && pwd); R=$(cd "$W/../.." && pwd)
S=${CSES_TMP:-/tmp/cses_work}; mkdir -p "$S"
H1=$(git -C "$R" rev-parse origin/main); n=${1:-1}
for i in $(seq "$n"); do
  L=$(gh api "repos/Jason0411202/Jason0411202.github.io/actions/runs?head_sha=$H1&per_page=3" --jq '.workflow_runs[] | [.id,.status,.conclusion] | @tsv')
  case "$L" in *completed*) break;; esac
  [ "$i" = "$n" ] || sleep 5
done
echo "${H1:0:7} $L"
