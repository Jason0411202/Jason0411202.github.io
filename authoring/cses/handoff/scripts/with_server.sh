#!/bin/bash
# 用法：bash with_server.sh <埠> <指令…>
# 指令執行期間提供本機預覽並設定 CSES_BASE，結束後自動關閉。指令在 authoring/cses 執行。
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); W=$(cd "$H/../.." && pwd); R=$(cd "$W/../.." && pwd)
S=${CSES_TMP:-/tmp/cses_work}; mkdir -p "$S"
port=$1; shift
(cd "$R" && exec node scripts/dev-server.mjs "$port") > "$S/dev_$port.log" 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null' EXIT
cd "$W" || exit 1
for i in $(seq 50); do curl -s -o /dev/null "http://127.0.0.1:$port/" && break; sleep 0.2; done
export CSES_BASE=http://127.0.0.1:$port/
"$@"
