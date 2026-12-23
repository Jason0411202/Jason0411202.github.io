#!/bin/bash
# 用法：bash with_server.sh 4173 bash handoff/scripts/shots.sh <NN> <題號…>
# 同時拍 1300 與 390 寬度的截圖，存到 $CSES_TMP/shot<NN>/。題目多時分成兩半，用不同的埠同時執行。
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); W=$(cd "$H/../.." && pwd); R=$(cd "$W/../.." && pwd)
S=${CSES_TMP:-/tmp/cses_work}; mkdir -p "$S"
NN=$1; shift; cd "$W" || exit 1
mkdir -p "$S/shot$NN"
python tools/page_shot.py "$NN" "$S/shot$NN" 1300 "$@" > "$S/shot$NN/1300-$1.log" 2>&1 &
a=$!
python tools/page_shot.py "$NN" "$S/shot$NN" 390 "$@" > "$S/shot$NN/390-$1.log" 2>&1 &
b=$!
wait $a $b
tail -qn 1 "$S/shot$NN/1300-$1.log" "$S/shot$NN/390-$1.log"
