## BFS 最短路徑與路徑還原
`bfs(s)` 求出 s 到每個點的最短距離 `dist` 與最短路徑上的前一個點 `par`，`getPath(t)` 沿著 `par` 還原一條從 s 到 t 的最短路徑，時間複雜度 O(n+m)。
使用前以 `adj.assign(n + 1, vector<int>())` 建立鄰接串列，點的編號為 1 到 n，無向邊要加入兩個方向，適用於每條邊長度都是 1 的圖。
```cpp
vector<vector<int>> adj;  // adj[u] 是 u 的鄰居
vector<int> dist, par;  // dist 為 -1 代表無法抵達，par[v] 是最短路徑上 v 的前一個點

// 從 s 出發做 BFS，求出每個點的最短距離與前一個點
void bfs(int s) {
    int n = (int)adj.size() - 1;
    dist.assign(n + 1, -1);
    par.assign(n + 1, 0);
    queue<int> q;
    dist[s] = 0;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (dist[v] != -1) continue;  // 第一次找到時的距離就是最短距離
            dist[v] = dist[u] + 1;
            par[v] = u;
            q.push(v);
        }
    }
}

// 回傳從 s 到 t 的一條最短路徑，t 無法抵達時回傳空的 vector
vector<int> getPath(int t) {
    vector<int> path;
    if (dist[t] == -1) return path;
    // 起點的 par 是 0，沿著 par 往回走到起點為止
    for (int v = t; v != 0; v = par[v]) path.push_back(v);
    reverse(path.begin(), path.end());
    return path;
}
```

## Dijkstra 最短路徑
`dijkstra(s)` 求出 s 到每個點的最短距離 `dist`，`dist` 為 `INF` 代表無法抵達，邊長不可為負數，時間複雜度 O(m log m)。
使用前以 `adj.assign(n + 1, vector<pair<int, int>>())` 建立鄰接串列，`adj[a]` 存放 `{b, c}` 代表 a 到 b 長度 c 的邊，點的編號為 1 到 n。
```cpp
const llt INF = LLONG_MAX;
vector<vector<pair<int, int>>> adj;  // adj[a] 存放 {b, c}，代表 a 到 b 長度 c 的邊
vector<llt> dist;

// 從 s 出發求出每個點的最短距離
void dijkstra(int s) {
    int n = (int)adj.size() - 1;
    dist.assign(n + 1, INF);
    // priority_queue 加上 greater 改成距離小的先出，first 是距離、second 是點
    priority_queue<pair<llt, int>, vector<pair<llt, int>>, greater<pair<llt, int>>> pq;
    dist[s] = 0;
    pq.push({0, s});
    while (!pq.empty()) {
        llt d = pq.top().first;
        int u = pq.top().second;
        pq.pop();
        if (d > dist[u]) continue;  // 過期的資料，u 已經用更短的距離處理過
        // 用 u 鬆弛每條從 u 出發的邊
        for (auto& e : adj[u]) {
            int v = e.first, c = e.second;
            if (dist[u] + c < dist[v]) {
                dist[v] = dist[u] + c;
                pq.push({dist[v], v});
            }
        }
    }
}
```

## Bellman-Ford 與負環
`bellmanFord(n, s, edges, dist)` 求出 s 到每個點的最短距離，存在從 s 能抵達的負環時回傳 true，此時 `dist` 不代表最短距離。
`findNegativeCycle(n, edges)` 找出圖中任意一個負環，依環的方向回傳且頭尾是同一個點，沒有負環時回傳空的 vector。
兩者的時間複雜度都是 O(nm)，邊存成邊串列 `vector<Edge>`，點的編號為 1 到 n，邊長可以是負數。
```cpp
const llt INF = LLONG_MAX;

struct Edge {
    int a, b;
    llt c;
};

// 從 s 出發求最短路徑，dist 為 INF 代表無法抵達，有從 s 能抵達的負環時回傳 true
bool bellmanFord(int n, int s, const vector<Edge>& edges, vector<llt>& dist) {
    dist.assign(n + 1, INF);
    dist[s] = 0;
    for (int k = 1; k <= n; k++) {
        bool changed = false;
        for (auto& e : edges) {
            if (dist[e.a] == INF) continue;  // 尚未抵達的點不能用來鬆弛
            if (dist[e.a] + e.c < dist[e.b]) {
                dist[e.b] = dist[e.a] + e.c;
                changed = true;
            }
        }
        if (!changed) return false;  // 距離都已確定，沒有負環
    }
    return true;  // 第 n 輪仍有更新，代表有負環
}

// 找出任意一個負環，沒有負環時回傳空的 vector
vector<int> findNegativeCycle(int n, const vector<Edge>& edges) {
    // 所有距離從 0 開始，等同於有一個連到每個點、邊長為 0 的虛擬起點
    vector<llt> dist(n + 1, 0);
    vector<int> parent(n + 1, 0);
    int x = 0;  // 最後一輪最後一個被鬆弛的點
    for (int k = 1; k <= n; k++) {
        x = 0;
        for (auto& e : edges) {
            if (dist[e.a] + e.c < dist[e.b]) {
                dist[e.b] = dist[e.a] + e.c;
                parent[e.b] = e.a;
                x = e.b;
            }
        }
    }
    vector<int> cycle;
    if (x == 0) return cycle;
    // 先往回走 n 步，保證走進負環
    for (int i = 0; i < n; i++) x = parent[x];
    // 從 x 往回繞一圈收集環上的點，再反轉成正確的順序
    cycle.push_back(x);
    for (int v = parent[x]; v != x; v = parent[v]) cycle.push_back(v);
    cycle.push_back(x);
    reverse(cycle.begin(), cycle.end());
    return cycle;
}
```

## 拓撲排序（Kahn 演算法）
`topoSort(n, adj)` 求出一組拓撲順序，回傳的點數少於 n 代表圖中有環，時間複雜度 O(n+m)。
`adj[u]` 存放 u 指向的點，點的編號為 1 到 n，依回傳的順序做 DP，就能在 DAG 上求最長路徑或路徑數量。
```cpp
// 回傳一組拓撲順序，圖中有環時回傳的點數會少於 n
vector<int> topoSort(int n, const vector<vector<int>>& adj) {
    vector<int> indeg(n + 1, 0);
    for (int u = 1; u <= n; u++) {
        for (int v : adj[u]) indeg[v]++;
    }
    // 入度為 0 的點沒有必須排在它前面的點，可以最先輸出
    queue<int> q;
    for (int u = 1; u <= n; u++) {
        if (indeg[u] == 0) q.push(u);
    }
    vector<int> order;
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        order.push_back(u);
        for (int v : adj[u]) {
            indeg[v]--;
            if (indeg[v] == 0) q.push(v);  // 必須排在 v 前面的點都已輸出
        }
    }
    return order;
}
```

## 並查集與 Kruskal 最小生成樹
`init(n)` 讓每個點自成一個集合，`find(x)` 回傳 x 所在集合的樹根，`unite(a, b)` 合併兩個集合並在原本就相同時回傳 false，均攤時間幾乎是常數。
`kruskal(n, edges)` 依成本由小到大挑邊求最小生成樹的總成本，`edges` 的每一項是 `{c, a, b}`，圖不連通時回傳 -1，時間複雜度 O(m log m)。
`sz[r]` 是以 r 為樹根的集合大小，只在樹根上有意義。
```cpp
vector<int> parent, sz;

// 一開始每個點自成一個集合
void init(int n) {
    parent.resize(n + 1);
    iota(parent.begin(), parent.end(), 0);
    sz.assign(n + 1, 1);
}

// 回傳 x 所在集合的樹根，並把路過的點直接接到樹根上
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

// 回傳最小生成樹的總成本，圖不連通時回傳 -1
llt kruskal(int n, vector<array<int, 3>> edges) {
    init(n);
    sort(edges.begin(), edges.end());  // 成本放在第一個位置，排序後由小到大
    llt total = 0;
    int counter = 0;  // 選入的邊數
    for (auto& e : edges) {
        // 兩端還不連通才選這條邊，否則會形成環
        if (unite(e[1], e[2])) {
            total += e[0];
            counter++;
        }
    }
    if (counter != n - 1) return -1;
    return total;
}
```

## 倍增（函數圖上走 k 步）
`buildLifting(t)` 建立倍增表，`t[x]` 是 x 的下一個點，點的編號為 1 到 n，`jump(x, k)` 回傳從 x 出發走 k 步後抵達的點。
建表的時間與空間都是 O(n log K)，每次查詢 O(log K)，K 是步數的上限，`LOG` 依 K 調整，k < 2^30 時取 30。
```cpp
const int LOG = 30;
vector<vector<int>> up;  // up[j][x] 是從 x 出發走 2^j 步後抵達的點

// 建立倍增表，t[0] 不使用
void buildLifting(const vector<int>& t) {
    int n = (int)t.size() - 1;
    up.assign(LOG, vector<int>(n + 1, 0));
    up[0] = t;
    // 走 2^j 步等於先走 2^(j-1) 步，再走 2^(j-1) 步
    for (int j = 1; j < LOG; j++) {
        for (int x = 1; x <= n; x++) up[j][x] = up[j - 1][up[j - 1][x]];
    }
}

// 回傳從 x 出發走 k 步後抵達的點
int jump(int x, int k) {
    // k 的第 j 個位元為 1 就跳 2^j 步
    for (int j = 0; j < LOG; j++) {
        if (k & (1 << j)) x = up[j][x];
    }
    return x;
}
```

## SCC（Kosaraju 演算法）
`kosaraju(n)` 以兩次 DFS 找出所有 SCC，回傳 SCC 的數量，`comp[u]` 是 u 所屬 SCC 的編號，時間複雜度 O(n+m)。
使用前以 `g.assign(n + 1, vector<int>())` 與 `rg.assign(n + 1, vector<int>())` 建立原圖與反向圖，邊 a → b 要加入 `g[a]` 與 `rg[b]`，點的編號為 1 到 n。
SCC 的編號順序就是縮點後的拓撲順序，遞迴深度可達 n，本機測試時需以 `ulimit -s unlimited` 放寬 stack。
```cpp
vector<vector<int>> g, rg;  // 原圖與反向圖
vector<bool> vis;
vector<int> order;  // 依照離開時間由早到晚排列的點
vector<int> comp;  // comp[u] 是 u 所屬 SCC 的編號，從 1 開始

// 第一次 DFS，所有鄰居都處理完才把 u 加入 order
void dfs1(int u) {
    vis[u] = true;
    for (int v : g[u]) {
        if (!vis[v]) dfs1(v);
    }
    order.push_back(u);
}

// 第二次 DFS，在反向圖上把同一個 SCC 的點標成編號 c
void dfs2(int u, int c) {
    comp[u] = c;
    for (int v : rg[u]) {
        if (comp[v] == 0) dfs2(v, c);
    }
}

// 回傳 SCC 的數量，縮點後的每條邊都由編號小的 SCC 指向編號大的 SCC
int kosaraju(int n) {
    vis.assign(n + 1, false);
    order.clear();
    for (int u = 1; u <= n; u++) {
        if (!vis[u]) dfs1(u);
    }
    // 依照離開時間由晚到早，在反向圖上找出每個 SCC
    comp.assign(n + 1, 0);
    int k = 0;
    for (int i = n - 1; i >= 0; i--) {
        int u = order[i];
        if (comp[u] == 0) {
            k++;
            dfs2(u, k);
        }
    }
    return k;
}
```

## 歐拉路徑（Hierholzer 演算法）
`eulerPath(s, m)` 找出從 s 出發、每條邊恰好經過一次的路徑，m 是邊數，時間複雜度 O(n+m)。
邊的編號為 0 到 m-1，無向邊 i 加入 `adj[a]` 的 `{b, i}` 與 `adj[b]` 的 `{a, i}`，有向邊只加入 `adj[a]`，點的編號為 1 到 n。
呼叫前先檢查度數條件，條件成立時回傳的長度不是 m+1 代表有邊無法從 s 抵達，同樣無解。
```cpp
vector<vector<pair<int, int>>> adj;  // adj[u] 的每一項是鄰居與邊的編號

// 回傳從 s 出發走過每條邊恰好一次的路徑
vector<int> eulerPath(int s, int m) {
    int n = (int)adj.size() - 1;
    vector<bool> used(m, false);
    vector<int> ptr(n + 1, 0);  // ptr[u] 是 adj[u] 中下一條要檢查的邊
    vector<int> st = {s}, path;
    while (!st.empty()) {
        int u = st.back();
        // 跳過從另一端已經走過的邊
        while (ptr[u] < (int)adj[u].size() && used[adj[u][ptr[u]].second]) ptr[u]++;
        if (ptr[u] == (int)adj[u].size()) {
            // u 沒有剩下的邊，彈出並加入 path
            path.push_back(u);
            st.pop_back();
        } else {
            // 沿著還沒走過的邊走到下一個點
            used[adj[u][ptr[u]].second] = true;
            st.push_back(adj[u][ptr[u]].first);
        }
    }
    reverse(path.begin(), path.end());  // 彈出的順序是路徑倒過來的順序
    return path;
}
```

## 最大流（Edmonds-Karp 演算法）
`maxFlow(s, t)` 反覆以 BFS 找增廣路徑，求出 s 到 t 的最大流，剩餘容量存在 (n+1)×(n+1) 的矩陣，適合 n 不超過約 500 的圖，時間複雜度 O(nm(n+m))。
使用前呼叫 `initFlow(n)`，再以 `addEdge(a, b, c)` 加入有向邊，無向邊兩個方向各加入一次，點的編號為 1 到 n。
結束後 `parent[v]` 不為 0 的點構成最小割中 s 的一側，原本的邊減少的剩餘容量就是它的流量。
```cpp
int n;
vector<vector<int>> adj;  // 鄰接串列，反向邊的終點也要加入
vector<vector<llt>> cap;  // cap[u][v] 是 u 到 v 的剩餘容量
vector<int> parent;  // 增廣路徑上每個點的前一個點，0 代表還沒走過

// 建立有 nodes 個點、沒有任何邊的流量網路
void initFlow(int nodes) {
    n = nodes;
    adj.assign(n + 1, vector<int>());
    cap.assign(n + 1, vector<llt>(n + 1, 0));
    parent.assign(n + 1, 0);
}

// 加入一條從 a 到 b、容量 c 的有向邊，重複的邊容量直接相加
void addEdge(int a, int b, llt c) {
    cap[a][b] += c;
    adj[a].push_back(b);
    adj[b].push_back(a);  // 兩個端點互相加入，BFS 才走得到反向邊
}

// BFS 找一條從 s 到 t 且每條邊剩餘容量都大於 0 的路徑，找得到就回傳 true
bool bfs(int s, int t) {
    fill(parent.begin(), parent.end(), 0);
    parent[s] = s;  // 起點的前一個點設成自己，代表已經走過
    queue<int> q;
    q.push(s);
    while (!q.empty()) {
        int u = q.front();
        q.pop();
        for (int v : adj[u]) {
            if (parent[v] == 0 && cap[u][v] > 0) {
                parent[v] = u;
                q.push(v);
            }
        }
    }
    return parent[t] != 0;
}

// 回傳 s 到 t 的最大流
llt maxFlow(int s, int t) {
    llt total = 0;
    while (bfs(s, t)) {
        // 這條路徑能送出的流量是路徑上最小的剩餘容量
        llt f = LLONG_MAX;
        for (int v = t; v != s; v = parent[v]) f = min(f, cap[parent[v]][v]);
        // 順向邊扣掉 f，反向邊加上 f，之後才能把流量退回改走別條路
        for (int v = t; v != s; v = parent[v]) {
            cap[parent[v]][v] -= f;
            cap[v][parent[v]] += f;
        }
        total += f;
    }
    return total;
}
```

## 二分圖最大匹配（匈牙利演算法）
`maxMatching(n, m)` 求出左側 n 個點、右側 m 個點的二分圖最大匹配的邊數，時間複雜度 O(n(m+k))，k 是邊數。
使用前以 `adj.assign(n + 1, vector<int>())` 建立左側點的鄰接串列，左側與右側的點都從 1 開始編號。
結束後 `match[b]` 是右側點 b 配對的左側點，0 代表沒有配對。
```cpp
vector<vector<int>> adj;  // adj[a] 是左側點 a 能配對的右側點
vector<int> match;  // match[b] 是右側點 b 目前配對的左側點，0 代表還沒有配對
vector<bool> vis;  // 這一輪搜尋中右側點是否已經嘗試過

// 嘗試替左側點 a 找到配對，必要時讓已經配對的左側點改找其他右側點
bool dfs(int a) {
    for (int b : adj[a]) {
        if (vis[b]) continue;
        vis[b] = true;
        // b 還沒有配對，或 b 的配對能改找其他右側點，就把 b 配給 a
        if (match[b] == 0 || dfs(match[b])) {
            match[b] = a;
            return true;
        }
    }
    return false;
}

// 回傳最大匹配的邊數
int maxMatching(int n, int m) {
    match.assign(m + 1, 0);
    int counter = 0;
    for (int a = 1; a <= n; a++) {
        vis.assign(m + 1, false);  // 每個左側點開始搜尋前都要清空
        if (dfs(a)) counter++;
    }
    return counter;
}
```
