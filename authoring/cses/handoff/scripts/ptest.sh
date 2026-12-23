#!/bin/bash
# 用法：bash with_server.sh 4173 bash handoff/scripts/ptest.sh <NN> <題號…>
# 線上版：CSES_BASE=https://jason0411202.github.io/ bash handoff/scripts/ptest.sh <NN> <題號…>
# 把播放器測試分成三份同時執行。
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); W=$(cd "$H/../.." && pwd); R=$(cd "$W/../.." && pwd)
S=${CSES_TMP:-/tmp/cses_work}; mkdir -p "$S"
NN=$1; shift; cd "$W" || exit 1
mkdir -p "$S/ptest"; rm -f "$S/ptest/$NN"-*.log
a=(); b=(); c=(); i=0
for id in "$@"; do case $((i%3)) in 0) a+=("$id");; 1) b+=("$id");; 2) c+=("$id");; esac; i=$((i+1)); done
pids=()
[ ${#a[@]} -gt 0 ] && { python tools/test_player.py "$NN" "${a[@]}" > "$S/ptest/$NN-1.log" 2>&1 & pids+=($!); }
[ ${#b[@]} -gt 0 ] && { python tools/test_player.py "$NN" "${b[@]}" > "$S/ptest/$NN-2.log" 2>&1 & pids+=($!); }
[ ${#c[@]} -gt 0 ] && { python tools/test_player.py "$NN" "${c[@]}" > "$S/ptest/$NN-3.log" 2>&1 & pids+=($!); }
wait "${pids[@]}"
grep -h "^==\|FAIL\|問題：" "$S/ptest/$NN"-*.log
