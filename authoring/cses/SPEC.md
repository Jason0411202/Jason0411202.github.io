# CSES 題解系列：基礎規格（SPEC）

本檔是最早的共用規格，只保留現在仍會用到的第 3、4、5、8 節（編號不變，方便其他規格引用）。
解題思路的格式以 SPEC_v2.md 為準，敘述方式與圖解以 SPEC_v3.md 為準；互相衝突時，編號大的優先。
程式都已在 CSES 通過，第 5 節只用來讀懂程式，**不要修改程式**。

## 3. md 原始檔格式（逐字照做）

檔名 `<KK>_<題號>.md`，UTF-8。結構、標題文字、順序、空行都照下面：

````
## <CSES 英文題名，一字不改>
### 技術
* <標籤>
* <標籤>
### 題目敘述
<中文翻譯，可以分段，段落之間空一行>

測資範圍
* <範圍>
* <範圍>

### 範例測資
Input:

<輸入，逐字照抄>

Output:

<輸出，逐字照抄>

### 解題思路
<一行一個想法>
<一行一個想法>

### AC 程式
```cpp
<程式>
```
````

- 有多組範例就重複 `Input:` 與 `Output:` 區塊。範例資料照 CSES 逐字抄，行尾不留空白。資料裡有 `*`、`#` 這類字元時，可以把那段資料包進 ``` code fence（產生器會自動拿掉 fence）。`tools\extract.py` 會自動比對你的範例與 CSES 原文，不一致就驗證失敗。
- 題目敘述裡需要表格、方格圖時，用 ``` code fence 包起來，產生器會原樣顯示成等寬字。
- 數學式寫成純文字，產生器會自動轉成上下標：`10^9`、`2·10^5`、`2^n`、`(z-1)^2`、`10^(d-1)`、`x_i`、`x_1, x_2, …, x_n`、`a_{i+1}`。不要寫 LaTeX（`\le`、`\cdot`），也不要自己寫 HTML 標籤。不等號用 ≤ ≥ ≠，乘號用 × 或 ·，省略號用 …。
- 行內 code 用反引號，產生器會轉成 `<code>`。用在以下幾種地方：
  - 要原樣輸出的字串：輸出 `YES`、`NO`、`NO SOLUTION`、`IMPOSSIBLE`、`-1`。
  - 題目裡的字元：「`.` 代表空格」「字元 `?`」。
  - 程式裡的東西：`int`、`long long`、`vector`、`multiset`、`lower_bound`、`while (t--)`、`1LL *`、`c - 'A'`、程式裡的變數名稱 `Max`、`dp[i]`。
- 數學變數與式子（n、k、x_i、O(n log n)、2^n）不加反引號。

## 4. 書寫規範

本系列以**出書級教材**為目標（專案 CLAUDE.md 第 3 節），在不生硬的前提下讓讀者一眼看出重點、化繁為簡。內容深度則沿用使用者原本的要求：每一步都講清楚、不跳步，競程新手也能看懂。

### 4.1 口吻

- **書面語，不用口語助詞**：不寫「就好」「記得」「看一眼」「搬來搬去」「其實」「啦」「嘛」「吧」「而已」「就這樣」。「就好」改「即可」，「記得開 long long」改「需使用 `long long`」，「記得關同步」改「輸入量大，需關閉同步以加快讀取」。
- **少用人稱代詞**：不用「你」「我」「我們」，改用無主語句或被動句。「你想要修改這個陣列」改成「目標是修改陣列，使其⋯⋯」；「我們可以發現」改成「可以發現」或直接陳述事實。
- **不誇大、不戲劇化**：不寫「超級簡單」「非常重要」「秒殺」「神奇」「輕鬆」「直觀十倍」，就事論事。
- **句法緊湊**：直接陳述事實或動作。
- **保留專業術語**：照 4.4 名詞表。

### 4.2 題目敘述（翻譯）

- 忠實翻譯 CSES 原文，以書面語敘述，不用第二人稱。所有影響解題或輸出格式的資訊都要寫進去，例如 YES／NO、`NO SOLUTION`、`-1`、`IMPOSSIBLE`、取模、輸出任意一組即可、有 t 筆測資、輸入的排列方式。
- 單一字母的變數直接貼著中文，不加空格，例如「長度為n的字串」「給定所有從1到n的數字」。要輸出的英文字前後加空格並用反引號，例如「輸出 `NO SOLUTION`。」
- 列是橫的 row，行是直的 column，照台灣用法。第 y 列第 x 行。
- 測資範圍寫在翻譯最後：空一行，寫一行「測資範圍」，下面用 `* ` 條列，例如 `* 1 ≤ n ≤ 2·10^5`、`* 0 ≤ a, b ≤ 10^9`、`* 1 ≤ k ≤ 10^18`。原題沒有 Constraints 時寫隱含的範圍，例如「棋盤固定是 8×8」「描述固定是 48 個字元」。
- 中文段落一律全形標點（，：；「」（）？）。

### 4.3 解題思路

內容要求：

- 每一步都講清楚，不跳步。先講「為什麼這樣做可行」，再講怎麼做，最後講複雜度與實作細節。
- 用到術語時，在這一題第一次出現的地方用一句話解釋它是什麼，例如「前綴和，也就是陣列開頭到每個位置的累加總和，可以在 O(1) 時間算出任意區間的總和」。完整原理留給章末的技巧總覽，這裡只需要一句話讓讀者跟得上。
- 寫出初學者容易出錯的地方：溢位要用 `long long`、輸入輸出量大要關同步、小 n 的特例、索引從 0 或從 1 開始、取模後相減要加回 MOD、重複元素的處理。
- 程式用到值得學的實作技巧時，補一行說明，例如方向陣列、外圍一圈當牆壁、`while (t--)`、`1LL *` 先轉型、位元枚舉、回溯、`lower_bound` 的回傳值、lambda 比較函式、`iota`。
- 內容要跟程式碼一致：同一個演算法、同樣的步驟順序、同樣的變數名稱。
- 寫出時間複雜度，並說明為什麼不會超時（例如「n 最大 2·10^5，O(n log n) 約 3.6·10^6 次運算」）。
- 用詞保守、就事論事。

格式規則（`tools\check_md.py` 會自動檢查）：

- **一行一個想法**，每一行都是完整的句子，**每一行都用「。」結尾**（包含最後一行）。產生器會把每一行轉成一個條列項目，所以行首不要自己加編號或 `-`、`*`。
- 不用「：」帶出解釋，不用「；」串句，不寫行內編號（1）（2）（3），不在括號裡補英文，括號盡量少用。
- 中文與英文、數字、式子、行內 code 之間加半形空格，例如「跟 1~n XOR 一次」「需使用 `long long`」「共 2^n 種」「n=1 時」。緊鄰全形標點時不加空格，例如「`Max`，」。
- 中文段落一律全形標點。

### 4.4 名詞表（台灣競程慣用）

原則：有通用中文名的用中文，慣用縮寫或 STL 名稱用英文。STL 與程式裡的名稱用反引號。

| 寫成 | 不要寫成 |
|------|----------|
| 線段樹、懶標記 | segment tree、lazy propagation |
| BIT（第一次出現時說明「BIT 又稱樹狀數組」） | Fenwick tree |
| 稀疏表 | sparse table |
| 並查集 | DSU、union-find |
| 前綴和、差分、二維前綴和 | prefix sum、difference array |
| 二分搜 | binary search、二分搜尋法 |
| 雙指標、滑動視窗 | two pointers、sliding window |
| 單調堆疊、單調佇列 | monotonic stack、單調棧、單調隊列 |
| 座標壓縮 | coordinate compression、離散化 |
| 掃描線 | sweep line |
| 拓撲排序 | topological sort |
| 最短路徑 | shortest path |
| 倍增 | binary lifting |
| 樹壓平 | Euler tour |
| 輕重鏈剖分 | HLD |
| 重心剖分 | centroid decomposition |
| 啟發式合併 | small to large |
| 換根 DP、樹 DP、區間 DP、位元 DP、數位 DP、背包 DP | rerooting、bitmask DP |
| 鄰接串列 | adjacency list、鄰接表 |
| 二分圖、二分圖匹配、最大流、最小割 | bipartite、max flow |
| 函數圖 | functional graph |
| 快速冪、矩陣快速冪 | fast exponentiation |
| 模反元素 | modular inverse、模逆元 |
| 質數篩 | sieve |
| 排容原理 | 容斥原理、inclusion-exclusion |
| 二項式係數 | binomial coefficient |
| 期望值、機率 | expected value |
| 博弈論、SG 函數 | game theory、Grundy number |
| 字串雜湊、後綴數組、後綴自動機 | string hashing、suffix array |
| AC 自動機 | Aho-Corasick |
| Z 演算法 | Z-function |
| 外積、凸包、鞋帶公式 | cross product、叉積、convex hull |
| 線性基 | XOR basis |
| 位元枚舉、折半枚舉 | bitmask enumeration、meet in the middle |
| 回溯、剪枝 | backtracking、pruning |
| 溢位、取模、字典序、子陣列、子序列、子字串 | overflow |

直接用英文的縮寫與專有名詞：BFS、DFS、DP、LCA、SCC、MST、KMP、2-SAT、LIS、XOR、AND、OR、mex、Dijkstra、Bellman-Ford、Floyd-Warshall、Manacher、Trie、Nim、Pick 定理、Burnside 引理、SOS DP、Prüfer 序列。第一次出現時用一句話說明它是什麼，例如「MST，也就是最小生成樹，是連通所有點且邊權總和最小的樹」。

### 4.5 技術標籤

- 每題 1 到 2 個，從 `tools\tags.json` 挑，挑最能代表解法核心的。
- 真的需要詞彙表沒有的標籤時可以新增，命名照 4.4，並在回報裡列出。

## 5. 程式規範

程式碼有兩個目的：能夠快速看懂對應解法的實作，以及學習競程高手或官解會用的實作技巧。所以程式要乾淨、精簡、可讀性高，像競程高手或官解會寫的，但不要刻意用冷門語法來縮短長度。

### 5.1 註解

- 每個邏輯步驟上方放一行繁體中文 `// ` 註解，內容對得上解題思路裡的句子。
- 不顯然的地方加行內註解，行尾空**兩格**再接 `//`，例如為什麼要用 `llt`、索引偏移代表什麼、剪枝為什麼成立。
- 顯而易見的行不用註解。
- 註解用簡潔的書面語，不用口語助詞與人稱代詞，不用「：」「；」，結尾不加「。」。例：`// 小於 Max 就補到與 Max 相等並累加差值，否則更新 Max`。

### 5.2 使用者的寫法習慣（一定要照做）

- 開頭固定是 `#include <bits/stdc++.h>` 與 `using namespace std;`。
- 需要 long long 時，在 `using namespace std;` 下一行加 `typedef long long int llt;`，程式裡一律寫 `llt`。用不到就不要加。真的需要 unsigned long long 時，再下一行加 `typedef unsigned long long int ullt;`。
- 換行一律用 `endl`，不用 `"\n"`。**唯一例外**：輸出行數很多（約 10^5 行以上），而且最大測資實測顯示 endl 的 flush 明顯拖慢時間（例如佔掉時限的 1/3 以上），才把大量輸出的那幾行改成 `"\n"`，並在解題思路寫一行原因，該行要出現 `"\n"` 字樣，例如「輸出多達 2·10^5 行，每行都用 `endl` 會反覆 flush 輸出緩衝區，因此這裡改用 `"\n"`。」
- 需要關同步時，在 main 最前面寫 `ios::sync_with_stdio(false);` 與 `cin.tie(nullptr);` 兩行，不加註解。
- 計數用的變數叫 `counter`，不叫 cnt。最大值、最小值的變數叫 `Max`、`Min`，不叫 mx、mn。
- 需要陣列時盡量用 `vector`，包含計數、方向陣列、標記、二維格子。
- 不要用三元運算子 `? :`。
- 不要用 do while。迴圈要在中間或最後判斷結束時，用 `while (1)` 搭配 `if (...) break;`。

### 5.3 其他規則

- K&R 大括號、4 個空格縮排，運算子前後加空格，例如 `for (int i = 0; i < n; i++)`、`cin >> n;`。
- 預設用 `int`，可能超過 int 的地方才用 `llt`，相乘前用 `1LL *` 先轉型。取模的答案、10^9 等級的數相加或乘 2 時直接用 `llt`。
- main 寫成 `int main() {`，結尾不寫 `return 0;`；無解時提前 `return 0;` 可以。
- 不放沒用到的巨集、typedef、除錯程式。不用 `#define`。
- 必須能用 `g++ -std=c++17 -O2 -Wall -Wextra` **零警告**編譯，也必須能用 `-std=c++11` 編譯（CSES 的 C++ 預設是 C++11）。因此不能用：structured binding `auto [a, b]`、generic lambda `[](auto x)`、`std::gcd`／`std::lcm`（改用 `__gcd`）、`make_unique`、數字分隔符 `1'000'000`、二進位字面值 `0b101`、`if constexpr`、`std::clamp`、`string_view`、`optional`、函式回傳型別推導。`__int128`、`__builtin_popcount` 等 GCC 內建可以用。
- 有號與無號比較會產生警告：`for (int i = 0; i < (int)v.size(); i++)` 或先存 `int m = v.size();`。
- 遞迴很深（例如 n = 2·10^5 的鏈狀樹做 DFS）時要評估 stack overflow 風險。CSES 的 stack 足夠大，一般遞迴深度 2·10^5 可行，但仍需在最大測資實測（verify.sh 已把 stack 上限放寬為 512 MB，與 CSES 的記憶體上限相同；自行測試時用 `ulimit -s unlimited` 模擬）。

## 8. 技巧總覽與模板速查（總覽 agent 專用）

### 8.1 位置與讀者

技巧總覽與模板速查放在每堂**最後**，在全部題目之後。讀者可能已經讀過前面的題目，也可能直接跳來查技巧，所以每個技巧都要能獨立閱讀。

### 8.2 技巧總覽：`src\<NN>_<slug>\_overview.html`

- 這是一段 HTML 片段，由主控端放進 `<section id="techniques">` 裡，外層的標題「技巧總覽」由主控端產生。
- 片段由多個技巧區塊組成，數量依章節需要（一般 5 到 12 個），順序由淺入深：

```html
<div class="cses-tech" id="c05-segment-tree">
  <h3>線段樹</h3>
  <p>⋯⋯</p>
  <h4>小標</h4>
  ⋯⋯
  <p class="cses-related">本章相關題目：<a href="#p1648">Dynamic Range Sum Queries</a>、<a href="#p1649">Dynamic Range Minimum Queries</a>。</p>
</div>
```

- **完整講解**：每個技巧依序講清楚
  1. 它解決什麼問題、為什麼需要它（先講暴力做法為什麼不夠快）。
  2. 核心想法與運作方式，配一個具體的小例子逐步推演（例如用一個 8 個元素的陣列實際走一次）。
  3. 時間與空間複雜度，以及為什麼是這個複雜度。
  4. 常見變形、使用時的注意事項。
  5. 本章哪些題目用到（`cses-related` 那一行，連結 `#p<題號>`）。
- 適合用圖說明的地方畫 SVG（8.4）。每個技巧至少一張圖或一個逐步推演的表格。
- 依 CLAUDE.md 的小節格式：概念講解 → 具體例子 → 必要時才加 callout。callout 的顏色就是語義：
  - `callout-tip`（紫）核心訣竅，**每個技巧區塊最多 1 個**，稀少使用。
  - `callout-info`（青）補充說明。`callout-success`（綠）推薦做法。`callout-warn`（橙）容易出錯的地方。`callout-danger`（紅）嚴重錯誤。
  - 寫法：`<div class="callout callout-warn"><div class="callout-icon">!</div><div class="callout-body"><strong>標題</strong>內容</div></div>`；tip 與 info 的 icon 是 `i`，success 是 `✓`，warn 與 danger 是 `!`。
- 可以用的元素：`p`、`h4`、`ul`／`ol`、`table`（`thead`／`tbody`）、`strong`、`code`、`div.diagram`（內含 `svg` 與 `div.diagram-caption`）、`div.callout`、`details.collapse`（`<summary>標題 <span class="collapse-tag">標籤</span></summary><div class="collapse-body">⋯⋯</div>`）、`div.code-block`（只放短的示意程式；完整模板放模板速查）。
- code-block 寫法（`<`、`>`、`&` 要寫成 `&lt;`、`&gt;`、`&amp;`）：

```html
<div class="code-block">
  <div class="code-block-header"><span class="code-block-lang">cpp</span><button class="code-copy-btn" type="button">複製</button></div>
<pre><code>for (int i = n; i &gt; 0; i -= i &amp; -i) sum += bit[i];</code></pre>
</div>
```

- 不可以用：`h1`、`h2`、`script`、`style`、元素上的 `style` 屬性（SVG 內部可以用 `fill`、`stroke` 等屬性）、`iframe`。
- **所有 id（技巧區塊、SVG marker、gradient）都要以 `c<NN>-` 開頭**，例如 `c05-segment-tree`、`c05-seg-arr`，避免同一頁的 id 互撞。
- 口吻照第 4 節（出書級書面語），名詞照 4.4。中文段落全形標點，中英數之間加空格。
- 參考資料（選用）：`src\<NN>_<slug>\_refs.md`，每行一筆 `- [標題](https://網址) — 說明`，最多 5 筆，例如 CSES Book 對應章節、cp-algorithms 對應頁面。
- 檢查：`python -I tools/check_overview.py <NN>`，必須 0 ERROR。

### 8.3 模板速查：`src\<NN>_<slug>\_templates.md`

- 每個模板一段，格式：

````
## <模板名稱>
<說明一到三行：用途、時間複雜度、怎麼使用（需要哪些全域變數、呼叫順序）>
```cpp
<核心片段>
```
````

- **核心片段**：只放核心 function 或 struct（例如並查集的 `find`、`unite`），不放 `#include`、`using namespace`、`typedef`、`main`。片段假設前面已經有 `#include <bits/stdc++.h>`、`using namespace std;`、`typedef long long int llt;`。
- 程式風格完全照第 5 節（llt、endl、vector、counter／Max／Min、不用三元運算子、K&R、4 空格），註解照 5.1。
- 一章的模板數量依需要，一般 3 到 8 個，挑本章反覆出現的實作。
- 模板程式都已驗證，不要修改。
### 8.4 SVG 風格

- `<svg viewBox="0 0 720 H" xmlns="http://www.w3.org/2000/svg" aria-label="圖的內容描述">`，寬度固定 720，高度依內容。外層包 `<div class="diagram">`，圖下方加 `<div class="diagram-caption">圖：⋯⋯</div>`。
- 字型：標籤用 `font-family="JetBrains Mono, monospace"`，圖標題用 `font-family="Syne, sans-serif"`。字級 11 到 14。中文字直接寫在 `<text>` 裡。
- 配色：一般方塊 `fill="#fafaf8" stroke="#d4d3cc"`；主要文字 `#0a0a0f`，次要文字 `#6b6b7e`；強調用紫 `#7c3aed`（淺底 `#ede9fe`）；需要第二種強調色時用橙 `#ff3d1f`、綠 `#15803d`（淺底 `#dcfce7`）、青 `#0f766e`（淺底 `#ccfbf1`）。
- 箭頭 marker 定義在 `<defs>`，id 以 `c<NN>-` 開頭。
- 圖要真的幫助理解：陣列格子與索引、樹的結構與節點值、指標移動的前後狀態、區間覆蓋關係、圖的邊與距離。
