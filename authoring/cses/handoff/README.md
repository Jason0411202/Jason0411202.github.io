# 交接說明：CSES 題解改成圖解與逐步動畫（v3）

2026-12-23 依使用者要求暫停。14 堂中有 13 堂已改成 v3 並上線，只剩第 13 堂 Advanced Graph Problems（28 題）：題目全部寫完，尚未試讀、建置與部署。

| 檔案 | 內容 |
|---|---|
| `README.md` | 現況、剩下的步驟、容易出錯的地方 |
| `reader.md` | 交給試讀 agent 的說明與派工範本 |
| `report.md` | 最後回報要用的材料：各堂數量、修正的原文錯誤、偏難的題目、沒做到的檢查 |
| `scripts/` | 這次用到的輔助腳本，用法寫在各檔開頭 |

這個資料夾只供交接使用。第 13 堂上線並完成最後回報之後即可整個刪除，想保留的腳本先移到 `tools/`。

## 1. 使用者的要求

寫作與畫圖的標準在 `../SPEC_v3.md`，以下只列規格以外的約定：

- 範圍是補完 CSES 所有課程的題解更新，目前只剩第 13 堂。
- **同時最多 2 個 subagent**（2026-12-23 起，原本是 5 個）。改寫題目用和主控端相同的模型，試讀用 sonnet、effort high。
- 主控端負責驗收，不能只看 subagent 的回報：每張檢查圖都要打開看過，每一題的文字都要讀過。
- 只改「解題思路」和圖。題名、標籤、題目敘述、範例、AC 程式一字不動，`<section id="p…">` 不改名。
- 解題思路原文如果有錯（數字、推論、事實），直接修正，並在最後回報。
- repo 是公開的，不放任何帳號、個人資料或暫存檔。
- 使用者在 2026-12-22 說明：每完成一堂，通過檢查後就直接部署，不必再問；一次只把完成的那一堂放進 `main`，未完成的留在工作分支。之後若有新的指示，以新的指示為準。
- 全部完成後更新 `SPEC_v3.md` 的狀態表，再用中文回報：每堂的連結、動畫和圖的數量、修正了哪些原文錯誤、哪幾題偏難、哪些檢查沒做到。

## 2. 目前狀態

- `main`：第 01 到 12 堂與第 14 堂都是 v3，已上線，線上檔案與 `main` 逐位元組相同。
- 工作分支 `claude/gifted-ride-uc6m20`：**第 13 堂的新內容只在這裡**。`main` 上第 13 堂的原始檔仍是「總覽 v2、題目 v1」，不要在 `main` 上重建第 13 堂。

第 13 堂的進度：

| 項目 | 狀態 |
|---|---|
| 25 題：3303、1134、1702、1757、1756、2177、2179、1707、3357、3111、3407、3408、3409、1677、1700、1701、1699、1703、1203、3308、3158、3358、1704、1705、1685 | 已驗收：文字讀過，檢查圖每一步都看過 |
| 3 題：3114、3149、1752 | 已寫完，文字讀過。**檢查圖還沒有看**（3114 只看過 `3114-detour`） |
| 技巧總覽（15 個區塊） | 文字讀過，1300 與 390 寬度的截圖都看過，沒有問題。這份總覽從未上線，會跟著第 13 堂第一次上線 |
| 試讀 | 28 題都還沒有做 |
| 正式建置、整堂檢查、截圖、部署 | 還沒有做，只做過試建 |

2026-12-23 以全部 28 題試建（`CSES_OUT=<暫存資料夾>`）的結果，供之後對照：

- 28 題，約 283 分鐘，57 個動畫、59 張靜態圖。
- `check_md`、`check_html`、`check_overview`、`check_dup` 都是 0 ERROR。`check_dup` 有 9 個 WARN，全部是第 3 節步驟 3 要移除的舊圖。
- `update_status.py --check`：0 problem(s)，AC 程式沒有變動。
- `check_retention.py`：只有 3114 列出 4 項，都是有意改寫。`coinDist[3]`、`coinDist[2]` 是舊的文字推演，已改成 `3114-run`；`head[v]` 改以文字說明鏈頭，並用 `head[x]`、`head[y]` 舉例；`__lg(x)` 改成程式實際使用的 `__lg(r - l + 1)`。
- `check_retention.py --overview 13`：1 項，`low[5] = 5 ≥ tin[4]`。舊總覽從 1 開始編號，現在 `1705-query` 第 4 步依程式從 0 開始編號，呈現同一個比較。

## 3. 接手步驟

指令都在 `authoring/cses/` 執行。先取得工作分支：

```bash
git fetch origin claude/gifted-ride-uc6m20
```

```bash
git checkout claude/gifted-ride-uc6m20
```

如果新的工作必須在另一個分支進行，就把它合併進去：`git merge origin/claude/gifted-ride-uc6m20`。

環境依 `SPEC_v3.md` 第 0 節準備。雲端容器已有 Chromium，設定以下兩個變數即可，暫存檔都會放在 `CSES_TMP`：

```bash
export CSES_BROWSER=/opt/pw-browsers/chromium CSES_TMP=/tmp/cses_work
```

### 步驟 1：驗收 3114、3149、1752

```bash
python tools/make_viz.py 13 --sheet $CSES_TMP/sheet13
```

這會產生全部 28 題的檢查圖，步驟 2 也會用到。打開三題的 PNG 逐步檢查：標籤是否重疊或被切掉，說明與畫面是否一致，顏色有沒有說明，文字提到的「第 N 步」是否對得上。圖太長時用 `scripts/crop.py` 切開。

### 步驟 2：試讀 28 題

依 `reader.md` 最後的範本派工，分成 3 到 4 組，同時最多 2 個。回報的問題由主控端修正。修改文字用 `tools/set_ideas.py`，改圖之後要重新產生檢查圖並打開看過。

### 步驟 3：移除不再使用的舊圖

`src/13_advanced_graph/_svg/` 裡有 9 張上一版的圖，沒有任何題目引用，`_backup_v2/13_advanced_graph/_svg/` 有逐位元組相同的備份：

`critical-cities-detour`、`forbidden-dfs-lowlink`、`girth-bfs-tree`、`mst-forced-edge`、`offices-merge`、`prufer-decode-tree`、`traversal-rebuild`、`two-paths-topo-order`、`walk-parity-states`

### 步驟 4：建置與檢查

先執行 `python tools/build.py 13`，再做這些檢查，互不相依的可以同時執行：

- `check_md.py`、`check_html.py`、`check_dup.py`、`check_overview.py`、`update_status.py --check`，都要是 0 ERROR。
- `python -I tools/check_retention.py src/13_advanced_graph/[0-9]*.md` 與 `--overview 13`，結果應與第 2 節相同。第 13 堂的比對基準是 v1，不加 `--base`。
- `python handoff/scripts/chk_missing.py src/13_advanced_graph/_anim`：0 個問題。
- `python handoff/scripts/underscore.py ../../lessons/cses/cses_13_advanced_graph.html`：只會列出 `INT_MAX`，屬於正常。
- 播放器測試與截圖：

```bash
bash handoff/scripts/with_server.sh 4173 bash handoff/scripts/ptest.sh 13 <題號…>
```

```bash
bash handoff/scripts/with_server.sh 4173 bash handoff/scripts/shots.sh 13 <題號…>
```

截圖每題都要看過，`scripts/pack.py` 可以把多題排在同一張圖。播放器測試或截圖執行期間不要重新建置。

- 複習中心抽查幾題：`bash handoff/scripts/with_server.sh 4173 python handoff/scripts/review_many.py <題號…>`。
- 首頁閱讀時間：`python -I tools/register_index.py`，再用 `git diff index.html` 確認只有分鐘數改變。

### 步驟 5：部署

先 commit 到工作分支，再把第 13 堂的檔案放進 `main`。`release.sh` 會先執行 `npm test` 與複習目錄建置，都通過才推送：

```bash
bash handoff/scripts/release.sh <commit 說明檔> authoring/cses/src/13_advanced_graph authoring/cses/_backup_v1/13_advanced_graph authoring/cses/_backup_v2/13_advanced_graph authoring/cses/build_summary.json lessons/cses/cses_13_advanced_graph.html index.html
```

推送後用 `scripts/actions.sh 20` 確認部署成功。`deploy-pages` 顯示找不到 `github-pages` artifact 時，重跑一次即可。接著對線上版重跑動畫測試，並確認線上檔案與 `main` 相同：

```bash
CSES_BASE=https://jason0411202.github.io/ bash handoff/scripts/ptest.sh 13 <題號…>
```

### 步驟 6：收尾

- 更新 `SPEC_v3.md` 開頭的狀態表與圖解數量表，刪除「不要在 `main` 重建第 13 章」的說明與 `handoff/` 的介紹。
- 依 `report.md` 整理最後回報。第 13 堂的試讀結果與修正也要補進去。
- 刪除 `handoff/`。

## 4. 容易出錯的地方

畫圖（`_viz/p<題號>.py`）：

- `s.step(說明)` 記錄的是呼叫當下的畫面，所以要先改畫面再呼叫。最後一次 `s.step` 之後不能再建立新元素，需要晚點出現的文字先建立成空字串，之後用 `.set(text=…)` 更新。
- 之後會改變的屬性（`op`、`dash`、`fw`）在建立時就要給定。
- 上一步的強調色要在下一步開始時改回來，否則看起來像又發生一次。
- 圖內文字不會自動轉換下標，要用 `sub()`、`sup()`。
- 內容寬度不超過 744，超過時 `make_viz.py` 會提示「圖太寬」。
- 修改 `tools/viz.py` 之後，重跑 `python tools/make_viz.py 01`，第 01 堂的 `_svg/`、`_anim/` 必須沒有差異。

文字：

- 不要寫沒有連結的題號，讀者不知道那是哪一題。同一堂用 `[[p1234]]`，其他堂寫成「第 03 堂〈`[[p1638]]`〉」。
- 列表中間不能放圖。小標不超過 20 字，不加結尾標點。
- 下標與次方只轉換「單一字母_單一字元」與「單一字母_{…}」，巢狀寫成 `2^{m(m-1)/2}`。
- 與總覽相同的字串超過 40 字時 `check_dup.py` 會提示，改寫即可。

流程：

- `release.sh` 只帶已經 commit 的內容，列出的路徑有未提交的修改時會拒絕執行。
- 分組的 agent 不執行 `build.py`、`register_index.py` 與 git 指令，只改自己題目的檔案。

## 5. 等待使用者決定

第 05 堂 3304 的 AC 程式有一句註解寫錯：`src/05_range_queries/` 中 3304 的 `vector<int> st;` 那一行寫「由前往後編號遞減、高度遞增」，實際上是**高度遞減**。使用者要求 AC 程式一字不動，所以沒有修改，需要在回報時詢問是否更正。
