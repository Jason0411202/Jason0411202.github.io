## 樹的 DFS（父節點、深度、子樹大小）
`dfs(1, 0)` 以節點 1 為根，求出每個節點的父節點 `par`、深度 `depth` 與子樹大小 `sz`，根的父節點記為 0，時間複雜度 O(n)。
使用前以 `adj.assign(n + 1, vector<int>())` 建立鄰接串列並存入每條邊的兩個方向，`par`、`depth`、`sz` 以 `assign(n + 1, 0)` 清空。
遞迴深度可達 n，鏈狀的樹在本機測試時需以 `ulimit -s unlimited` 放寬 stack，要避免遞迴時改用技巧總覽中的 BFS 順序。
```cpp
vector<vector<int>> adj;  // adj[u] 是與 u 相鄰的節點
vector<int> par, depth, sz;

// 以 u 為根的子樹，求出父節點、深度與子樹大小
void dfs(int u, int p) {
    par[u] = p;
    sz[u] = 1;
    for (int v : adj[u]) {
        if (v == p) continue;  // 不走回父節點
        depth[v] = depth[u] + 1;
        dfs(v, u);
        sz[u] += sz[v];  // 遞迴返回時，v 的子樹大小已經算好
    }
}
```

## 樹直徑（兩次 BFS）
`diameter(a, b)` 回傳樹直徑的長度，並把一條直徑的兩個端點存進 a 與 b，共做兩次 BFS，時間複雜度 O(n)。
使用前設定 `n` 與 `adj`，節點編號為 1 到 n。
節點 u 的最遠距離等於 u 到 a 與 u 到 b 的較大值，需要時再呼叫 `bfs(a)` 與 `bfs(b)` 求出。
```cpp
int n;
vector<vector<int>> adj;

// 從 s 出發做 BFS，回傳 s 到每個節點的距離
vector<int> bfs(int s) {
    vector<int> dist(n + 1, -1);  // -1 代表尚未走到
    queue<int> q;
    dist[s] = 0;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (dist[v] != -1) continue;  // 已經走過，父節點也包含在內
            dist[v] = dist[u] + 1;
            q.push(v);
        }
    }
    return dist;
}

// 回傳直徑長度，並把直徑的兩個端點存進 a 與 b
int diameter(int& a, int& b) {
    // 從節點 1 出發的最遠點是某一條直徑的端點
    vector<int> d1 = bfs(1);
    a = max_element(d1.begin() + 1, d1.end()) - d1.begin();
    // 從 a 出發的最遠點與 a 構成一條直徑
    vector<int> da = bfs(a);
    b = max_element(da.begin() + 1, da.end()) - da.begin();
    return da[b];
}
```

## 換根 DP（每個節點的距離總和）
先呼叫 `dfs1(1, 0, 0)` 再呼叫 `dfs2(1, 0)`，`ans[u]` 即為節點 u 到所有節點的距離總和，時間複雜度 O(n)。
使用前設定 `n` 與 `adj`，並以 `assign(n + 1, 0)` 清空 `sub` 與 `ans`，距離總和最大約 n^2/2，因此以 `llt` 儲存。
換成其他換根問題時，`dfs1` 求出子樹內的資訊，`dfs2` 改寫根從 u 移到子節點 v 時答案的變化量。
```cpp
int n;
vector<vector<int>> adj;
vector<int> sub;  // sub[u] 是以節點 1 為根時，u 的子樹大小
vector<llt> ans;  // ans[u] 是 u 到所有節點的距離總和

// 第一次 DFS，求出子樹大小，並把每個節點的深度累加到 ans[1]
void dfs1(int u, int p, int depth) {
    sub[u] = 1;
    ans[1] += depth;
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs1(v, u, depth + 1);
        sub[u] += sub[v];
    }
}

// 第二次 DFS，由父節點的答案推出子節點的答案
void dfs2(int u, int p) {
    for (int v : adj[u]) {
        if (v == p) continue;
        // v 子樹內的 sub[v] 個節點近 1，其餘 n - sub[v] 個節點遠 1
        ans[v] = ans[u] + n - 2 * sub[v];
        dfs2(v, u);
    }
}
```

## 倍增 LCA（第 k 個祖先、LCA、兩點距離）
`build(n, root)` 以 BFS 求出深度並建立倍增表，時間 O(n log n)，之後 `kth(x, k)`、`lca(a, b)`、`dist(a, b)` 每次 O(log n)。
使用前把每條邊的兩個方向存進 `adj`，節點編號為 1 到 n，`kth` 在祖先不存在時回傳 0。
`LOG` 要滿足 2^LOG 大於最大深度，n ≤ 2·10^5 時取 18，以 BFS 建表不需要遞迴，鏈狀的樹也能直接使用。
```cpp
const int LOG = 18;  // 2^LOG 要大於最大深度，n ≤ 2·10^5 時取 18
vector<vector<int>> adj;
vector<vector<int>> up;  // up[j][v] 是 v 往上 2^j 層的祖先，0 代表超出根節點
vector<int> depth;

// 以 root 為根做 BFS 求出父節點與深度，再依 j 由小到大填倍增表
void build(int n, int root) {
    up.assign(LOG, vector<int>(n + 1, 0));
    depth.assign(n + 1, 0);
    vector<int> order = {root};  // BFS 順序，同時當作佇列
    for (int i = 0; i < (int)order.size(); i++) {
        int v = order[i];
        for (int u : adj[v]) {
            if (u == up[0][v]) continue;  // 樹上已拜訪過的鄰居只有父節點
            up[0][u] = v;
            depth[u] = depth[v] + 1;
            order.push_back(u);
        }
    }
    // 往上 2^j 層等於連續兩次往上 2^(j-1) 層
    for (int j = 1; j < LOG; j++) {
        for (int v = 1; v <= n; v++) up[j][v] = up[j - 1][up[j - 1][v]];
    }
}

// x 往上 k 層的祖先，不存在時回傳 0
int kth(int x, int k) {
    if (k > depth[x]) return 0;  // 往上 k 層會超出根節點
    for (int j = 0; j < LOG; j++) {
        if (k & (1 << j)) x = up[j][x];
    }
    return x;
}

int lca(int a, int b) {
    // 讓 a 是較深的節點，先把 a 往上移到與 b 同一層
    if (depth[a] < depth[b]) swap(a, b);
    a = kth(a, depth[a] - depth[b]);
    if (a == b) return a;  // b 就是 a 的祖先
    // j 由大到小嘗試，往上 2^j 層後仍不相同才一起跳
    for (int j = LOG - 1; j >= 0; j--) {
        if (up[j][a] != up[j][b]) {
            a = up[j][a];
            b = up[j][b];
        }
    }
    return up[0][a];  // a 與 b 停在 LCA 正下方
}

// 兩點距離是深度和減去兩倍的 LCA 深度
int dist(int a, int b) {
    return depth[a] + depth[b] - 2 * depth[lca(a, b)];
}
```

## 樹壓平（子樹對應連續區間）
`dfs(1, 0)` 依 DFS 順序替節點重新編號，節點 v 的子樹恰好是新編號 `tin[v]` 到 `tout[v]` 的連續區間，`ver[t]` 是新編號為 t 的節點，時間複雜度 O(n)。
使用前以 `assign(n + 1, 0)` 清空 `tin`、`tout`、`ver`，並把 `timer` 設為 0。
節點 v 的值放在位置 `tin[v]`，子樹查詢就變成區間查詢，搭配 BIT 或線段樹即可支援修改。
```cpp
vector<vector<int>> adj;
vector<int> tin, tout, ver;  // v 的子樹是新編號 tin[v] 到 tout[v]，ver[t] 是新編號為 t 的節點
int timer = 0;  // 目前用到的最大編號

// DFS 依第一次拜訪的順序替節點編號，新編號從 1 開始
void dfs(int v, int p) {
    tin[v] = ++timer;
    ver[timer] = v;
    for (int u : adj[v]) {
        if (u != p) dfs(u, v);
    }
    tout[v] = timer;  // 離開 v 時，子樹中的節點都已編號
}
```

## 輕重鏈剖分（把路徑拆成區間）
先呼叫 `dfs1(1, 0)` 再呼叫 `dfs2(1, 1)`，每條重鏈在 `pos` 上佔據連續的位置，`pathSegments(a, b)` 把 a 到 b 的路徑拆成 O(log n) 段位置區間，每段再交給線段樹查詢。
使用前以 `assign(n + 1, 0)` 清空 `par`、`depth`、`sz`、`heavy`、`head`、`pos`，並把 `curPos` 設為 0，位置從 0 開始編號。
回傳的最後一段區間中較淺的端點就是 LCA，u 的子樹則是位置 `pos[u]` 到 `pos[u] + sz[u] - 1`。
```cpp
vector<vector<int>> adj;
vector<int> par, depth, sz, heavy, head, pos;
int curPos = 0;  // 下一個要分配的位置

// 第一次 DFS，求父節點、深度、子樹大小與重兒子
void dfs1(int u, int p) {
    par[u] = p;
    sz[u] = 1;
    for (int v : adj[u]) {
        if (v == p) continue;
        depth[v] = depth[u] + 1;
        dfs1(v, u);
        sz[u] += sz[v];
        // 子樹最大的子節點是重兒子，heavy[u] 為 0 代表還沒有
        if (heavy[u] == 0 || sz[v] > sz[heavy[u]]) heavy[u] = v;
    }
}

// 第二次 DFS，h 是 u 所在重鏈的鏈頭，先走重兒子讓同一條重鏈的位置連續
void dfs2(int u, int h) {
    head[u] = h;
    pos[u] = curPos++;
    if (heavy[u] != 0) dfs2(heavy[u], h);
    for (int v : adj[u]) {
        if (v != par[u] && v != heavy[u]) dfs2(v, v);  // 輕兒子是新重鏈的鏈頭
    }
}

// 把 a 到 b 的路徑拆成位置區間 [l, r]，每次讓鏈頭較深的一點跳到上一條重鏈
vector<pair<int, int>> pathSegments(int a, int b) {
    vector<pair<int, int>> res;
    while (head[a] != head[b]) {
        if (depth[head[a]] < depth[head[b]]) swap(a, b);
        res.push_back({pos[head[a]], pos[a]});
        a = par[head[a]];
    }
    // 同一條重鏈上，深度較淺的點位置較小
    if (depth[a] > depth[b]) swap(a, b);
    res.push_back({pos[a], pos[b]});
    return res;
}
```

## 樹上啟發式合併（子樹中不同顏色的數量）
先呼叫 `dfs1(1, 0)` 再呼叫 `dfs2(1, 0, true)`，`ans[u]` 是 u 的子樹中不同顏色的數量，每個節點最多被加入 O(log n) 次，時間複雜度 O(n log n)。
使用前把顏色座標壓縮到 0 到 n-1 並存進 `c`，`ver` 與 `counter` 以 `assign(n, 0)` 清空，其餘陣列以 `assign(n + 1, 0)` 清空，`timer` 與 `distinct` 設為 0。
換成其他子樹統計時，只需修改 `add`、清空統計的方式與記錄答案的那一行。
```cpp
vector<vector<int>> adj;
vector<int> c, sz, heavy, tin, tout, ver, counter, ans;  // c[u] 是壓縮後的顏色
int timer = 0;  // 下一個要分配的 DFS 序編號
int distinct = 0;  // 計數陣列中出現次數大於 0 的顏色數

// 第一次 DFS，求子樹大小與重兒子，並做樹壓平
void dfs1(int u, int p) {
    sz[u] = 1;
    tin[u] = timer;
    ver[timer++] = u;
    for (int v : adj[u]) {
        if (v == p) continue;
        dfs1(v, u);
        sz[u] += sz[v];
        // 子樹最大的子節點是重兒子，heavy[u] 為 0 代表還沒有
        if (heavy[u] == 0 || sz[v] > sz[heavy[u]]) heavy[u] = v;
    }
    tout[u] = timer;  // u 的子樹是編號 tin[u] 到 tout[u] - 1
}

// 把節點 u 的顏色加進統計
void add(int u) {
    if (counter[c[u]] == 0) distinct++;
    counter[c[u]]++;
}

// 算出 u 子樹中每個節點的答案，keep 為 true 時保留 u 子樹的統計，否則清空
void dfs2(int u, int p, bool keep) {
    // 先處理輕兒子，結束後統計會被清空，重兒子的統計才能留到最後
    for (int v : adj[u]) {
        if (v != p && v != heavy[u]) dfs2(v, u, false);
    }
    // 最後處理重兒子，保留它的統計
    if (heavy[u] != 0) dfs2(heavy[u], u, true);
    // 加入輕兒子的整棵子樹與 u 本身，統計就成為 u 的子樹
    for (int v : adj[u]) {
        if (v == p || v == heavy[u]) continue;
        for (int t = tin[v]; t < tout[v]; t++) add(ver[t]);
    }
    add(u);
    ans[u] = distinct;
    // 不保留時把 u 子樹的計數歸零，進入時計數陣列是空的，所以 distinct 直接歸零
    if (!keep) {
        for (int t = tin[u]; t < tout[u]; t++) counter[c[ver[t]]] = 0;
        distinct = 0;
    }
}
```

## 重心剖分（長度恰為 k 的路徑數）
`decompose(1)` 之後 `ans` 是恰好由 k 條邊組成的路徑數，每條路徑在它經過的第一個重心被計算一次，時間複雜度 O(n log n)。
使用前設定 `n`、`k`、`adj`，以 `assign(n + 1, 0)` 清空 `sz`、以 `assign(n + 1, false)` 清空 `removed`，並把 `ans` 設為 0。
只需要重心時，呼叫 `calcSize(1, 0)` 後執行 `findCentroid(1, 0, n)` 即可；換成其他路徑統計時，修改 `decompose` 中配對與加入 `counter` 的部分。
```cpp
int n, k;
vector<vector<int>> adj;
vector<int> sz;
vector<bool> removed;  // 已被選為重心而刪除的節點
llt ans = 0;  // 路徑數最大約 n^2/2，超過 int

// 以 u 為根的子樹大小，不走進已刪除的節點
int calcSize(int u, int p) {
    sz[u] = 1;
    for (int v : adj[u]) {
        if (v != p && !removed[v]) sz[u] += calcSize(v, u);
    }
    return sz[u];
}

// 往子樹大小超過 total / 2 的子節點移動，走不動時就是重心
int findCentroid(int u, int p, int total) {
    for (int v : adj[u]) {
        if (v != p && !removed[v] && sz[v] > total / 2) return findCentroid(v, u, total);
    }
    return u;
}

// cur[d] 累計子樹中與重心距離為 d 的節點數，距離超過 k 的節點無法配對
void collect(int u, int p, int d, vector<int>& cur) {
    if ((int)cur.size() == d) cur.push_back(0);  // 第一次走到距離 d，長度只差一格
    cur[d]++;
    if (d == k) return;
    for (int v : adj[u]) {
        if (v != p && !removed[v]) collect(v, u, d + 1, cur);
    }
}

// 找出重心，計算經過重心的路徑，刪除重心後處理剩下的連通塊
void decompose(int u) {
    int total = calcSize(u, 0);
    int c = findCentroid(u, 0, total);
    removed[c] = true;
    vector<int> counter(1, 1);  // counter[d] 是先前與 c 距離為 d 的節點數，c 本身距離為 0
    for (int v : adj[c]) {
        if (removed[v]) continue;
        vector<int> cur(1, 0);  // 子樹中的節點與 c 距離至少為 1，cur[0] 不使用
        collect(v, c, 1, cur);
        // 距離為 d 的點與先前距離為 k - d 的點組成恰好 k 條邊的路徑
        for (int d = 1; d < (int)cur.size(); d++) {
            if (k - d < (int)counter.size()) ans += 1LL * cur[d] * counter[k - d];
        }
        // 查詢完才把這棵子樹加進 counter，避免同一棵子樹的兩點配對
        if (counter.size() < cur.size()) counter.resize(cur.size(), 0);
        for (int d = 1; d < (int)cur.size(); d++) counter[d] += cur[d];
    }
    // 刪除 c 之後，剩下的每個連通塊各自處理
    for (int v : adj[c]) {
        if (!removed[v]) decompose(v);
    }
}
```
