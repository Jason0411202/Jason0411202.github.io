#!/bin/bash
# 用法：bash handoff/scripts/release.sh <commit 說明檔> <路徑…>（路徑從 repo 根目錄算起）
# 把工作分支上這些路徑「已提交」的內容放進 main：先在暫存的 worktree 執行 npm test 與複習目錄建置，
# 都通過才推送 main（推送後會自動部署），再把 main 併回工作分支並推送。沒有列出的路徑不會進入 main。
set -e
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); W=$(cd "$H/../.." && pwd); R=$(cd "$W/../.." && pwd)
S=${CSES_TMP:-/tmp/cses_work}; mkdir -p "$S"
MSG=$(realpath "$1"); shift
cd $R; B=$(git branch --show-current); C=$(git rev-parse HEAD)
[ -z "$(git status --porcelain -- "$@")" ] || { echo "這些路徑還有未提交的修改"; exit 1; }
git fetch -q origin main; rm -rf $S/rel; git worktree prune; git worktree add -q --detach $S/rel origin/main; cd $S/rel
for p in "$@"; do git rm -rq --cached --ignore-unmatch -- "$p"; rm -rf -- "$p"; git checkout -q $C -- "$p"; done
git -c core.quotepath=off diff --cached --stat | tail -4
git diff --cached --quiet && { echo "沒有變動"; exit 1; }
git commit -q -F "$MSG"
(npm test > $S/rel_test.log 2>&1 && echo ok > $S/rel_t || echo bad > $S/rel_t) & (npm run -s review:build > $S/rel_build.log 2>&1 && echo ok > $S/rel_b || echo bad > $S/rel_b) & wait
grep -E "^# (pass|fail)" $S/rel_test.log; tail -n 1 $S/rel_build.log
[ "$(cat $S/rel_t)$(cat $S/rel_b)" = okok ] || { echo "測試或目錄建置失敗，沒有推送"; exit 1; }
git push -q origin HEAD:main; echo "main ← $(git log --oneline -1)"
cd $R; git fetch -q origin main; git merge -q --no-edit origin/main; git push -q origin $B; git worktree remove --force $S/rel
echo "分支與 main 的差異：$(git diff --stat origin/main HEAD | tail -1)"
