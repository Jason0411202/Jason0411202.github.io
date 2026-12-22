## 恰好 k 個逆序數對的排列
`inversionPermutation(n, k)` 回傳 1 到 n 的排列，恰好有 k 個逆序數對，需滿足 0 ≤ k ≤ n(n-1)/2，時間複雜度 O(n)。
由左往右，剩下 m 個數字時，若 k ≥ m - 1 就放入剩下的最大值並把 k 減去 m - 1，否則放入最小值，每一步之後剩下的 k 都不超過剩下數字所能形成的上限。
k 最大約 n^2/2，需使用 `llt`。
```cpp
// 回傳 1 到 n 的排列，恰好有 k 個逆序數對，需滿足 0 ≤ k ≤ n(n-1)/2
vector<int> inversionPermutation(int n, llt k) {
    vector<int> p;
    int lo = 1, hi = n;  // 尚未放入的數字恰好是連續的一段 lo 到 hi
    for (int i = 0; i < n; i++) {
        int m = n - i;  // 尚未放入的數字個數
        // 放入最大值形成 m - 1 個逆序數對，否則放入最小值不形成逆序數對
        if (k >= m - 1) {
            p.push_back(hi);
            hi--;
            k -= m - 1;
        } else {
            p.push_back(lo);
            lo++;
        }
    }
    return p;
}
```

## 指定最長遞增與最長遞減長度的排列
`monotonePermutation(n, a, b)` 回傳 1 到 n 的排列，最長遞增子序列的長度恰好為 a、最長遞減子序列的長度恰好為 b，需滿足 1 ≤ a, b ≤ n，無解時回傳空的 `vector`，時間複雜度 O(n)。
有解若且唯若 a + b - 1 ≤ n ≤ a·b，構造方式是把 1 到 n 依序切成 a 段，段內由大到小，第一段恰好 b 個，其餘每段 1 到 b 個。
Monotone Subsequences 要求兩者的較大值為 k，n > k^2 時無解，否則取 a 為 n/k 無條件進位、b = k 即可。
```cpp
// 回傳最長遞增子序列長度為 a、最長遞減子序列長度為 b 的排列，無解時回傳空的 vector
vector<int> monotonePermutation(int n, int a, int b) {
    if (n < a + b - 1 || 1LL * a * b < n) return {};
    // 每段的長度，第一段 b 個，其餘每段先放 1 個
    vector<int> len(a, 1);
    len[0] = b;
    int rest = n - b - (a - 1);  // 還沒有分配的個數
    // 剩下的個數依序補給第 2 段以後的各段，每段最多補到 b 個
    for (int i = 1; i < a && rest > 0; i++) {
        int add = min(rest, b - 1);
        len[i] += add;
        rest -= add;
    }
    // 數值由小到大分給各段，段內由大到小放入
    vector<int> p;
    int start = 1;
    for (int i = 0; i < a; i++) {
        for (int x = start + len[i] - 1; x >= start; x--) p.push_back(x);
        start += len[i];
    }
    return p;
}
```

## 排列的環分解
`permutationCycles(nxt)` 把排列拆成數個環，`nxt[v]` 是數字 v 指向的數字，編號從 1 開始，`nxt[0]` 不使用，時間複雜度 O(n)。
每個環依箭頭順序存放，環內最後一個數字指回第一個數字，環的個數為 c 時，以交換兩個元素的方式把排列排序最少需要 n - c 次。
Third Permutation 先令 `nxt[a[i]] = b[i]`，把所有環依序接成一列 s，再令每個數字對應到 s 中往後兩格的數字。
```cpp
// 把排列拆成數個環，nxt[v] 是 v 指向的數字，編號從 1 開始
vector<vector<int>> permutationCycles(const vector<int>& nxt) {
    int n = (int)nxt.size() - 1;
    vector<vector<int>> cycles;
    vector<bool> visited(n + 1, false);
    for (int v = 1; v <= n; v++) {
        if (visited[v]) continue;
        // 從 v 沿著箭頭走，走回 v 時整個環已經走完
        vector<int> cyc;
        int u = v;
        while (!visited[u]) {
            visited[u] = true;
            cyc.push_back(u);
            u = nxt[u];
        }
        cycles.push_back(cyc);
    }
    return cycles;
}
```

## 質數篩與質數和配對
`primePairing(n)` 回傳 `b`，使 `b[1]` 到 `b[n]` 是 1 到 n 的排列，而且每個 i + `b[i]` 都是質數，`b[0]` 不使用，時間複雜度 O(n log log n)。
每一輪取大於 m 的最小質數 p，把 p - m 到 m 兩兩配對，由伯特蘭假設可知 p ≤ 2m，所以只需篩到 2n，而且每一輪 m 至少減少 1。
`sieve(N)` 回傳 `isPrime`，`isPrime[x]` 代表 x 是否為質數，需滿足 N ≥ 1，也可以單獨使用。
```cpp
// 質數篩，回傳 isPrime，isPrime[x] 代表 x 是否為質數，需滿足 N ≥ 1
vector<bool> sieve(int N) {
    vector<bool> isPrime(N + 1, true);
    isPrime[0] = false;
    isPrime[1] = false;
    for (int i = 2; 1LL * i * i <= N; i++) {
        if (!isPrime[i]) continue;
        // 比 i × i 小的倍數已經被更小的質因數標記過
        for (int j = i * i; j <= N; j += i) isPrime[j] = false;
    }
    return isPrime;
}

// 回傳 b，b[1] 到 b[n] 是 1 到 n 的排列，而且每個 i + b[i] 都是質數
vector<int> primePairing(int n) {
    vector<bool> isPrime = sieve(2 * n);
    vector<int> b(n + 1);
    int m = n;  // 尚未配對的數字是 1 到 m
    while (m > 0) {
        // 大於 m 的最小質數 p，由伯特蘭假設可知 p ≤ 2m
        int p = m + 1;
        while (!isPrime[p]) p++;
        // p - m 到 m 兩兩配對，每一對的和都是 p
        for (int i = p - m; i <= m; i++) b[i] = p - i;
        m = p - m - 1;
    }
    return b;
}
```

## Havel-Hakimi 演算法
`havelHakimi(x, edges)` 判斷度數序列能否由簡單圖實現，簡單圖是沒有重邊也沒有自環的圖，`x[i]` 是點 i 的度數，編號從 1 開始，`x[0]` 不使用，有解時回傳 `true` 並把所有邊存進 `edges`。
每次取出剩餘度數最多的點 v，讓它與其餘剩餘度數最多的 d 個點各連一條邊，其他點不到 d 個時無解，時間複雜度 O((n + e) log n)，e 是邊數。
取出的 d 個點先存在 `back`，全部取完後再放回，避免同一個點在同一步被取出兩次。
```cpp
// 依度數序列 x 建立簡單圖，有解時回傳 true 並把所有邊存進 edges
bool havelHakimi(const vector<int>& x, vector<pair<int, int>>& edges) {
    int n = (int)x.size() - 1;
    edges.clear();
    // 佇列存放剩餘度數與編號，只放剩餘度數大於 0 的點
    priority_queue<pair<int, int>> pq;
    for (int i = 1; i <= n; i++) {
        if (x[i] > 0) pq.push({x[i], i});
    }
    while (!pq.empty()) {
        // 取出剩餘度數最多的點 v，它還需要 d 條邊
        int d = pq.top().first, v = pq.top().second;
        pq.pop();
        if ((int)pq.size() < d) return false;  // 其他還需要連邊的點不到 d 個
        // v 與剩餘度數最多的 d 個點各連一條邊
        vector<pair<int, int>> back;
        for (int k = 0; k < d; k++) {
            pair<int, int> u = pq.top();
            pq.pop();
            edges.push_back({v, u.second});
            if (u.first > 1) back.push_back({u.first - 1, u.second});
        }
        // 全部取完後再放回，避免同一個點被取出兩次
        for (int k = 0; k < (int)back.size(); k++) pq.push(back[k]);
    }
    return true;
}
```

## 區塊的貪心著色
`colorPieces(g, counter)` 替方格中的每個區塊選一種顏色，`g[i][j]` 是格子所屬區塊的編號，編號為 0 到 `counter - 1`，相鄰的兩個不同區塊顏色一定不同，時間複雜度 O(nm)。
依編號順序，每個區塊選第一個沒有被已上色的相鄰區塊用掉的顏色，區塊外框的單位邊最多 P 條時，最多用到 P + 1 種顏色，L 形三格骨牌的 P = 8。
Filling Trominos 輸出時把顏色 c 換成字母 `'A' + c`。
```cpp
// 回傳每個區塊的顏色，g[i][j] 是格子所屬區塊的編號，相鄰的不同區塊顏色不同
vector<int> colorPieces(const vector<vector<int>>& g, int counter) {
    int n = g.size(), m = g[0].size();
    // 掃過每一對上下或左右相鄰的格子，記錄相鄰的區塊
    vector<vector<int>> adj(counter);
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) {
            if (i + 1 < n && g[i][j] != g[i + 1][j]) {
                adj[g[i][j]].push_back(g[i + 1][j]);
                adj[g[i + 1][j]].push_back(g[i][j]);
            }
            if (j + 1 < m && g[i][j] != g[i][j + 1]) {
                adj[g[i][j]].push_back(g[i][j + 1]);
                adj[g[i][j + 1]].push_back(g[i][j]);
            }
        }
    }
    // 依編號順序，每個區塊選第一個沒被已上色的相鄰區塊用掉的顏色
    vector<int> color(counter, -1);
    for (int k = 0; k < counter; k++) {
        int deg = adj[k].size();  // 相鄰的單位邊數，答案一定落在 0 到 deg 之間
        vector<bool> used(deg + 1, false);
        for (int t = 0; t < deg; t++) {
            int col = color[adj[k][t]];
            if (col >= 0 && col <= deg) used[col] = true;
        }
        int c = 0;
        while (used[c]) c++;
        color[k] = c;
    }
    return color;
}
```

## 方格漢彌爾頓路徑的判定
`ok(h, w, sy, sx, ty, tx)` 判斷 h×w 方格中是否有從 (sy, sx) 走到 (ty, tx)、經過每格恰好一次的路徑，座標從 0 開始，時間複雜度 O(1)。
依序檢查起點與終點相同、一列或一行、西洋棋盤著色、兩列或兩行、三列或三行且另一邊為偶數的條件，每一條無解條件都有證明，其餘情況有解則是引用 Itai、Papadimitriou 與 Szwarcfiter 在 1982 年證明的定理。
構造路徑時，每次把矩形切成兩塊或剝下邊條之前，先用 `ok` 確認每個子問題都有解，遞迴就不需要回溯。
```cpp
// h×w 的方格中從 (sy, sx) 到 (ty, tx) 是否有經過每格恰好一次的路徑，座標從 0 開始
bool ok(int h, int w, int sy, int sx, int ty, int tx) {
    if (sy == ty && sx == tx) return h * w == 1;
    // 只有一列或一行時，兩端必須是頭尾兩格
    if (h == 1 || w == 1) {
        if (sy == 0 && sx == 0 && ty == h - 1 && tx == w - 1) return true;
        return ty == 0 && tx == 0 && sy == h - 1 && sx == w - 1;
    }
    // 西洋棋盤著色，左上角是顏色 0
    int cs = (sy + sx) % 2, ct = (ty + tx) % 2;
    // 格數為偶數時兩端顏色不同，格數為奇數時兩端都是顏色 0
    if (h * w % 2 == 0 && cs == ct) return false;
    if (h * w % 2 == 1 && (cs == 1 || ct == 1)) return false;
    // 只有兩列時兩端不可同在中間的某一行，只有兩行時同理
    if (h == 2 && sx == tx && sx > 0 && sx < w - 1) return false;
    if (w == 2 && sy == ty && sy > 0 && sy < h - 1) return false;
    // 三列偶數行的例外，(py, px) 是顏色 1 的一端，(qy, qx) 是顏色 0 的一端
    int py = sy, px = sx, qy = ty, qx = tx;
    if (cs == 0) {
        swap(py, qy);
        swap(px, qx);
    }
    if (h == 3 && w % 2 == 0 && (px < qx - 1 || (py == 1 && px < qx))) return false;
    if (w == 3 && h % 2 == 0 && (py < qy - 1 || (px == 1 && py < qy))) return false;
    return true;
}
```
