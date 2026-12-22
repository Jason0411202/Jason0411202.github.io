## 並查集
維護多個不相交的集合，支援合併兩個集合與判斷兩點是否在同一個集合，搭配路徑壓縮與按大小合併後，每次操作的均攤時間接近常數，用於 Transfer Speeds Sum、MST Edge Check、MST Edge Set Check、MST Edge Cost、Network Breakdown 與 Flight Route Requests。
先呼叫 `init(n)` 讓 0 到 n 各自成為一個集合，`find(x)` 回傳 x 所在集合的樹根，`unite(a, b)` 在兩點原本不連通時合併並回傳 `true`，`sz[find(x)]` 是 x 所在集合的大小。
同時需要兩個並查集時，把這些變數與函式包進 `struct`，如 MST Edge Set Check。
```cpp
vector<int> parent, sz;  // sz[r] 是以 r 為樹根的集合大小

// 0 到 n 每個點各自成為一個集合
void init(int n) {
    parent.resize(n + 1);
    iota(parent.begin(), parent.end(), 0);
    sz.assign(n + 1, 1);
}

// 找出 x 所在集合的樹根，回傳前把路過的點直接接到樹根上
int find(int x) {
    if (parent[x] == x) return x;
    return parent[x] = find(parent[x]);
}

// 合併 a 與 b 所在的集合，原本就在同一個集合時回傳 false
bool unite(int a, int b) {
    a = find(a);
    b = find(b);
    if (a == b) return false;
    if (sz[a] < sz[b]) swap(a, b);  // 小的集合接到大的集合底下
    parent[b] = a;
    sz[a] += sz[b];
    return true;
}
```

## Dijkstra
求單一起點到每個點的最短距離，邊權必須是非負整數，時間複雜度 O(m log m)，用於 Visiting Cities 與 Bus Companies。
`g[u]` 存放 `{v, w}`，代表 u 到 v 有一條邊權為 w 的邊，回傳的 `dist[v]` 等於 `INF` 代表無法抵達。
求每個點到終點的距離時，把每條邊反向存成另一張圖，再從終點呼叫一次。
```cpp
const llt INF = 1e18;  // 代表無法抵達，兩個相加仍不會溢位

// 從 s 出發的 Dijkstra，回傳 s 到每個點的最短距離
vector<llt> dijkstra(const vector<vector<pair<int, int>>>& g, int s) {
    vector<llt> dist(g.size(), INF);
    // greater 讓距離小的先出，first 是距離、second 是點
    priority_queue<pair<llt, int>, vector<pair<llt, int>>, greater<pair<llt, int>>> pq;
    dist[s] = 0;
    pq.push({0, s});
    while (!pq.empty()) {
        llt d = pq.top().first;
        int u = pq.top().second;
        pq.pop();
        if (d > dist[u]) continue;  // 過期的資料，u 已經用更短的距離處理過
        // 用 u 的距離更新相鄰的點
        for (auto& e : g[u]) {
            int v = e.first, w = e.second;
            if (d + w < dist[v]) {
                dist[v] = d + w;
                pq.push({dist[v], v});
            }
        }
    }
    return dist;
}
```

## 拓撲排序與 Kahn 演算法
`topoSort` 不斷取出入度為 0 的點，回傳一種拓撲排序，長度小於 n 代表圖中有環，時間複雜度 O(n + m)，用於 Flight Route Requests 與 Split into Two Paths。
把 `queue` 換成 `priority_queue<int, vector<int>, greater<int>>` 會得到字典序最小的拓撲排序。
`smallFirst` 讓點 1 盡量排前面，其次是點 2，依此類推，做法是在反向圖上每次取出編號最大、沒有後續點的點排在最後，時間複雜度 O(n log n + m)，用於 Course Schedule II。
```cpp
// Kahn 演算法，點的編號為 1 到 n，回傳的順序長度小於 n 代表圖中有環
vector<int> topoSort(const vector<vector<int>>& adj, int n) {
    vector<int> indeg(n + 1, 0);
    for (int u = 1; u <= n; u++) {
        for (int v : adj[u]) indeg[v]++;
    }
    // 入度為 0 的點沒有尚未排入的前置點，可以排在目前的最前面
    queue<int> q;
    for (int v = 1; v <= n; v++) {
        if (indeg[v] == 0) q.push(v);
    }
    vector<int> order;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        order.push_back(u);
        // 排入 u 之後，它指向的點入度減 1
        for (int v : adj[u]) {
            indeg[v]--;
            if (indeg[v] == 0) q.push(v);
        }
    }
    return order;
}

// 編號小的點盡量排前面，由後往前每次放入編號最大、沒有尚未排入的後續點的點
vector<int> smallFirst(const vector<vector<int>>& adj, int n) {
    vector<vector<int>> radj(n + 1);  // 反向邊，radj[v] 存指向 v 的點
    vector<int> outdeg(n + 1, 0);
    for (int u = 1; u <= n; u++) {
        for (int v : adj[u]) {
            radj[v].push_back(u);
            outdeg[u]++;
        }
    }
    priority_queue<int> pq;  // 大根堆，每次取出編號最大的點
    for (int v = 1; v <= n; v++) {
        if (outdeg[v] == 0) pq.push(v);
    }
    vector<int> order;  // 由後往前的順序
    while (!pq.empty()) {
        int x = pq.top();
        pq.pop();
        order.push_back(x);
        // x 排入後，指向 x 的點都少了一個尚未排入的後續點
        for (int p : radj[x]) {
            outdeg[p]--;
            if (outdeg[p] == 0) pq.push(p);
        }
    }
    // 反轉後才是由前往後的順序
    reverse(order.begin(), order.end());
    return order;
}
```

## Prüfer 序列的編碼與還原
`pruferEncode` 每次移除編號最小的葉節點並記下它的鄰居，把 n 個節點的樹轉成長度 n-2 的序列，`pruferDecode` 依序把編號最小的葉節點連到序列中的下一個數字，還原出樹，兩者都是 O(n log n)，用於 Prüfer Code。
節點編號為 1 到 n，需滿足 n ≥ 2，`adj` 是樹的鄰接串列，還原時每個節點的度數等於它在序列中出現的次數加 1。
```cpp
// 由樹求 Prüfer 序列，每次移除編號最小的葉節點並記下它唯一的鄰居
vector<int> pruferEncode(const vector<vector<int>>& adj, int n) {
    vector<int> deg(n + 1, 0);
    priority_queue<int, vector<int>, greater<int>> leaves;  // 小根堆，堆頂是編號最小的葉節點
    for (int v = 1; v <= n; v++) {
        deg[v] = adj[v].size();
        if (deg[v] == 1) leaves.push(v);
    }
    vector<bool> removed(n + 1, false);
    vector<int> code;
    for (int i = 0; i < n - 2; i++) {
        int leaf = leaves.top();
        leaves.pop();
        removed[leaf] = true;
        // 葉節點只剩一個還沒移除的鄰居，記下它並把它的度數減 1
        for (int x : adj[leaf]) {
            if (removed[x]) continue;
            code.push_back(x);
            deg[x]--;
            if (deg[x] == 1) leaves.push(x);
        }
    }
    return code;
}

// 由長度 n-2 的 Prüfer 序列還原樹，回傳 n-1 條邊
vector<pair<int, int>> pruferDecode(const vector<int>& code, int n) {
    // 節點的度數等於它在序列中出現的次數加 1
    vector<int> deg(n + 1, 1);
    for (int x : code) deg[x]++;
    priority_queue<int, vector<int>, greater<int>> leaves;
    for (int v = 1; v <= n; v++) {
        if (deg[v] == 1) leaves.push(v);
    }
    vector<pair<int, int>> edges;
    for (int x : code) {
        // 編號最小的葉節點連到序列中的下一個數字
        int leaf = leaves.top();
        leaves.pop();
        edges.push_back({leaf, x});
        deg[x]--;
        if (deg[x] == 1) leaves.push(x);
    }
    // 最後剩下的兩個節點之間有一條邊
    int a = leaves.top();
    leaves.pop();
    edges.push_back({a, leaves.top()});
    return edges;
}
```

## 橋與割點
一次 DFS 求出每個點的 `tin` 與 `low`，同時標記所有橋與割點，時間複雜度 O(n + m)，用於 Strongly Connected Edges 與 Forbidden Cities。
`adj[u]` 存放 `{v, 邊的編號}`，以邊的編號判斷是否走回父節點，因此重邊也能正確處理。
使用前把 `tin` 與 `low` 開成 n+1 格並設為 0，`isBridge` 開 m 格，`isCut` 開 n+1 格，再對每個 `tin` 為 0 的點呼叫 `dfs(v, -1)`。
```cpp
vector<vector<pair<int, int>>> adj;  // adj[u] 存放 u 的鄰居與該邊的編號
vector<int> tin, low;  // tin 是拜訪順序，low 是子樹經過一條非樹邊能回到的最小 tin
vector<bool> isBridge, isCut;
int timer = 0;

// 從 u 做 DFS，pe 是走到 u 的樹邊編號，根節點傳入 -1
void dfs(int u, int pe) {
    tin[u] = low[u] = ++timer;
    int children = 0;  // DFS 樹上的子節點數
    for (auto e : adj[u]) {
        int v = e.first, id = e.second;
        if (id == pe) continue;  // 只跳過走來的那一條邊，重邊仍會被考慮
        if (tin[v] == 0) {
            // 樹邊，走完 v 的子樹後用 low[v] 更新 low[u]
            children++;
            dfs(v, id);
            low[u] = min(low[u], low[v]);
            if (low[v] > tin[u]) isBridge[id] = true;  // v 的子樹回不到 u 或 u 的祖先
            if (pe != -1 && low[v] >= tin[u]) isCut[u] = true;  // v 的子樹回不到 u 的祖先
        } else {
            // 非樹邊一定連到祖先或子孫，連到祖先時 tin[v] 較小
            low[u] = min(low[u], tin[v]);
        }
    }
    // 根節點有兩個以上的子節點時，刪掉根會把這些子樹分開
    if (pe == -1 && children >= 2) isCut[u] = true;
}
```

## SCC 與 Kosaraju 演算法
第一次 DFS 在原圖記錄每個點的離開順序，第二次依離開時間由晚到早在反向圖上 DFS，每次走到的尚未分配的點就是一個 SCC，時間複雜度 O(n + m)，用於 New Flight Routes。
使用前把 `g` 與 `rg` 開成 n+1 格，每條邊 u→v 存進 `g[u]`，反向存進 `rg[v]`。
`kosaraju(n)` 回傳 SCC 的個數 k，`comp[u]` 是 u 所屬 SCC 的編號，縮點圖中的每條邊都由編號小的 SCC 指向編號大的 SCC。
```cpp
vector<vector<int>> g, rg;  // 原圖與反向圖
vector<bool> vis;
vector<int> order;  // 依離開時間由早到晚排列的點
vector<int> comp;  // comp[u] 是 u 所屬 SCC 的編號，-1 代表還沒分配

// 第一次 DFS，所有鄰居都處理完才把 u 加入 order
void dfs1(int u) {
    vis[u] = true;
    for (int v : g[u]) {
        if (!vis[v]) dfs1(v);
    }
    order.push_back(u);
}

// 第二次 DFS，在反向圖上把走得到且還沒分配的點標成 SCC c
void dfs2(int u, int c) {
    comp[u] = c;
    for (int v : rg[u]) {
        if (comp[v] == -1) dfs2(v, c);
    }
}

// 回傳 SCC 的個數，點的編號為 1 到 n
int kosaraju(int n) {
    vis.assign(n + 1, false);
    order.clear();
    for (int u = 1; u <= n; u++) {
        if (!vis[u]) dfs1(u);
    }
    comp.assign(n + 1, -1);
    int k = 0;
    // 依離開時間由晚到早，在反向圖上找出每個 SCC
    for (int i = n - 1; i >= 0; i--) {
        int u = order[i];
        if (comp[u] == -1) {
            dfs2(u, k);
            k++;
        }
    }
    return k;
}
```

## 倍增求樹上路徑最大邊權
預先算出每個點往上 2^j 層的祖先 `up[j][v]` 與途中的最大邊權 `upMax[j][v]`，建表為 O(n log n)，之後每次查詢兩點之間路徑的最大邊權只需 O(log n)，用於 MST Edge Cost。
`tree[v]` 存放 `{u, w}`，邊權為正，呼叫 `buildLift(tree, root)` 之後即可使用 `pathMax(a, b)`，a 等於 b 時回傳 0。
`LOG = 17` 適用於 n ≤ 1.3·10^5，點數更多時調大 `LOG`，改成求最小值時把 `max` 換成 `min` 並調整初始值。
```cpp
const int LOG = 17;  // 深度差小於 2^17
vector<vector<int>> up, upMax;  // up[j][v] 是 v 往上 2^j 層的祖先，upMax[j][v] 是途中的最大邊權
vector<int> depth;

// 以 root 為根建表，節點 0 當作根節點上方的虛擬節點
void buildLift(const vector<vector<pair<int, int>>>& tree, int root) {
    int n = tree.size() - 1;
    up.assign(LOG, vector<int>(n + 1, 0));
    upMax.assign(LOG, vector<int>(n + 1, 0));
    depth.assign(n + 1, 0);
    // BFS 求出深度、父節點與連到父節點的邊權，不用遞迴以免鏈狀的樹遞迴過深
    queue<int> q;
    q.push(root);
    while (!q.empty()) {
        int v = q.front();
        q.pop();
        for (auto& e : tree[v]) {
            int u = e.first;
            if (u == up[0][v]) continue;  // 不走回父節點
            up[0][u] = v;
            upMax[0][u] = e.second;
            depth[u] = depth[v] + 1;
            q.push(u);
        }
    }
    // 往上 2^j 層等於先往上 2^(j-1) 層再往上 2^(j-1) 層，最大邊權取兩段的較大者
    for (int j = 1; j < LOG; j++) {
        for (int v = 1; v <= n; v++) {
            up[j][v] = up[j - 1][up[j - 1][v]];
            upMax[j][v] = max(upMax[j - 1][v], upMax[j - 1][up[j - 1][v]]);
        }
    }
}

// 回傳 a 到 b 路徑上的最大邊權
int pathMax(int a, int b) {
    int Max = 0;
    // 讓 a 是較深的點，往上跳到與 b 同一層，途中記錄最大邊權
    if (depth[a] < depth[b]) swap(a, b);
    int diff = depth[a] - depth[b];
    for (int j = 0; j < LOG; j++) {
        if (diff & (1 << j)) {
            Max = max(Max, upMax[j][a]);
            a = up[j][a];
        }
    }
    if (a == b) return Max;  // b 是 a 的祖先
    // j 由大到小嘗試，往上 2^j 層後仍不相同才一起跳
    for (int j = LOG - 1; j >= 0; j--) {
        if (up[j][a] != up[j][b]) {
            Max = max({Max, upMax[j][a], upMax[j][b]});
            a = up[j][a];
            b = up[j][b];
        }
    }
    // 兩點停在 LCA 正下方，各走一條邊到達 LCA
    return max({Max, upMax[0][a], upMax[0][b]});
}
```

## 輕重鏈剖分
把樹拆成多條重鏈，同一條重鏈上的點 `pos` 連續，任一條路徑都能拆成 O(log n) 段連續區間，建構為 O(n)，用於 Tree Coin Collecting I 與 Tree Coin Collecting II。
呼叫 `buildHLD(adj, root)` 之後，`lca(a, b)` 求最低共同祖先，`pathRanges(a, b)` 回傳路徑對應的 `pos` 區間，每段再交給稀疏表或線段樹查詢。
全程以 BFS 順序處理，不用遞迴，鏈狀的樹也不會遞迴過深。
```cpp
vector<int> par, depth, heavy, head, pos;  // heavy[v] 是 v 的重兒子，0 代表葉節點

// 以 root 為根建立輕重鏈剖分，同一條重鏈上越上方的點 pos 越小
void buildHLD(const vector<vector<int>>& adj, int root) {
    int n = adj.size() - 1;
    par.assign(n + 1, 0);
    depth.assign(n + 1, 0);
    heavy.assign(n + 1, 0);
    head.assign(n + 1, 0);
    pos.assign(n + 1, 0);
    // BFS 順序 order 同時當作佇列，父節點一定排在子節點前面
    vector<int> order = {root};
    for (int i = 0; i < (int)order.size(); i++) {
        int v = order[i];
        for (int u : adj[v]) {
            if (u == par[v]) continue;  // 不走回父節點
            par[u] = v;
            depth[u] = depth[v] + 1;
            order.push_back(u);
        }
    }
    // 倒著累加子樹大小，子樹最大的子節點是重兒子
    vector<int> sz(n + 1, 1);
    for (int i = n - 1; i >= 1; i--) {
        int v = order[i];
        sz[par[v]] += sz[v];
        if (heavy[par[v]] == 0 || sz[v] > sz[heavy[par[v]]]) heavy[par[v]] = v;
    }
    // 從每個鏈頭沿重兒子往下分配連續的位置
    int cur = 0;
    for (int v : order) {
        if (v != root && heavy[par[v]] == v) continue;  // 重兒子不是鏈頭
        for (int u = v; u != 0; u = heavy[u]) {
            head[u] = v;
            pos[u] = cur;
            cur++;
        }
    }
}

// 每次讓鏈頭較深的點移到鏈頭的父節點，直到兩點在同一條重鏈上
int lca(int a, int b) {
    while (head[a] != head[b]) {
        if (depth[head[a]] < depth[head[b]]) swap(a, b);
        a = par[head[a]];
    }
    // 兩點在同一條重鏈上，較淺的點就是 LCA
    if (depth[a] < depth[b]) return a;
    return b;
}

// 把 a 到 b 的路徑拆成 pos 區間，每段的左端點不超過右端點
vector<pair<int, int>> pathRanges(int a, int b) {
    vector<pair<int, int>> res;
    while (head[a] != head[b]) {
        if (depth[head[a]] < depth[head[b]]) swap(a, b);
        res.push_back({pos[head[a]], pos[a]});
        a = par[head[a]];
    }
    // 兩點在同一條重鏈上，較淺的點位置較小
    if (depth[a] > depth[b]) swap(a, b);
    res.push_back({pos[a], pos[b]});
    return res;
}
```

## 樹同構與 AHU 編號
`shapeId` 由下往上替每棵子樹的形狀編號，子樹編號排序後的串列相同才得到相同的編號，兩棵有根樹同構若且唯若根的編號相同，時間複雜度 O(n log n)，用於 Tree Isomorphism I。
`unrootedId` 先用 `subtreeSize` 找出一到兩個重心，以重心為根求編號，有兩個重心時切開中間的邊，兩半的編號排序後成對，用於 Tree Isomorphism II。
比較的兩棵樹要共用同一個 `ids`，每筆測資開始時先清空，遞迴深度等於樹高。
```cpp
map<vector<int>, int> ids;  // 排序後的子樹編號串列 → 形狀編號

// 回傳以 u 為根的子樹的形狀編號，p 是 u 的父節點
int shapeId(const vector<vector<int>>& adj, int u, int p) {
    // 求出每個子節點的子樹編號，排序後消除子樹順序的影響
    vector<int> ch;
    for (int v : adj[u]) {
        if (v != p) ch.push_back(shapeId(adj, v, u));
    }
    sort(ch.begin(), ch.end());
    // 出現過的形狀沿用原本的編號，否則以 map 的大小當作新編號
    auto it = ids.find(ch);
    if (it != ids.end()) return it->second;
    int id = ids.size();
    ids[ch] = id;
    return id;
}

// 回傳 u 的子樹大小，並把拿掉之後每一塊都不超過 n/2 個點的 u 加入 cent
int subtreeSize(const vector<vector<int>>& adj, int u, int p, int n, vector<int>& cent) {
    int sz = 1, Max = 0;  // Max 是拿掉 u 之後最大連通塊的大小
    for (int v : adj[u]) {
        if (v == p) continue;
        int s = subtreeSize(adj, v, u, n, cent);
        sz += s;
        Max = max(Max, s);
    }
    Max = max(Max, n - sz);  // u 上方那一塊的大小
    if (Max <= n / 2) cent.push_back(u);
    return sz;
}

// 無根樹的形狀編號，只有一個重心時第二項為 -1
pair<int, int> unrootedId(const vector<vector<int>>& adj, int n) {
    vector<int> cent;
    subtreeSize(adj, 1, 0, n, cent);
    if (cent.size() == 1) return {shapeId(adj, cent[0], 0), -1};
    // 把另一個重心當作父節點傳入，DFS 只會走訪自己這一半
    int a = shapeId(adj, cent[0], cent[1]);
    int b = shapeId(adj, cent[1], cent[0]);
    return {min(a, b), max(a, b)};
}
```
