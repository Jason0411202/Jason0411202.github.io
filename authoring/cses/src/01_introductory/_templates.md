## mex（標記陣列）
`mex(v)` 回傳 `v` 中沒有出現過的最小非負整數，時間複雜度 O(k)，k 是 `v` 的元素個數。
k 個數最多佔據 0 到 k 之中的 k 個值，因此答案不超過 k，標記陣列開 k+1 格即可，負數與大於 k 的數直接略過。
```cpp
// 回傳 v 中沒有出現過的最小非負整數
int mex(const vector<int>& v) {
    int k = v.size();
    // 答案一定不超過 k，只需標記 0 到 k
    vector<bool> seen(k + 1, false);
    for (int x : v) {
        if (0 <= x && x <= k) seen[x] = true;
    }
    // 從 0 開始往上找第一個沒有被標記的數字
    int res = 0;
    while (seen[res]) res++;
    return res;
}
```

## 格雷碼（鏡射構造）
`grayCode(n)` 回傳長度 n 的格雷碼，共 2^n 個字串，相鄰兩個字串恰好差一個位元，時間複雜度 O(2^n · n)。
長度 k 的清單由長度 k-1 的清單構造，前半段照原本的順序在前面加 0，後半段把清單倒過來在前面加 1。
第 i 個字串恰好是整數 `i ^ (i >> 1)` 的 n 位二進位表示，需要單獨某一項時可以直接計算。
```cpp
// 回傳長度 n 的格雷碼，相鄰兩個字串恰好差一個位元
vector<string> grayCode(int n) {
    vector<string> code = {"0", "1"};  // 從長度 1 的 0、1 開始
    for (int k = 2; k <= n; k++) {
        int m = code.size();
        vector<string> nxt;
        // 前半段照原本的順序，每個字串前面加 0
        for (int i = 0; i < m; i++) nxt.push_back("0" + code[i]);
        // 後半段把清單倒過來，每個字串前面加 1
        for (int i = m - 1; i >= 0; i--) nxt.push_back("1" + code[i]);
        code = nxt;
    }
    return code;
}
```

## 位元枚舉子集
`subsetSums(a)` 以位元枚舉列出 a 的所有子集，回傳的 `sum[mask]` 是 `mask` 選到的元素總和，時間複雜度 O(2^n · n)。
`mask` 的第 i 個位元為 1 代表選了 `a[i]`，`mask` 從 0 跑到 2^n-1 即可涵蓋全部 2^n 個子集。
n ≤ 20 時約 2·10^7 次運算，總和可能超過 `int`，因此以 `llt` 儲存。
```cpp
// 位元枚舉，sum[mask] 是 mask 選到的元素總和
vector<llt> subsetSums(const vector<int>& a) {
    int n = a.size();
    vector<llt> sum(1 << n, 0);
    for (int mask = 0; mask < (1 << n); mask++) {
        for (int i = 0; i < n; i++) {
            if (mask & (1 << i)) sum[mask] += a[i];  // 第 i 個位元是 1 代表選了 a[i]
        }
    }
    return sum;
}
```

## next_permutation 列出所有排列
`allPermutations(s)` 依字典序回傳 s 的所有不同排列，重複的字元不會產生重複的排列。
先排序成字典序最小的排列，再反覆呼叫 `next_permutation`，回傳 `false` 代表已經沒有下一個排列。
每次呼叫最多 O(n)，總時間複雜度 O(n! · n)，適用於 n 不超過 10 左右的情況。
```cpp
// 依字典序列出 s 的所有不同排列
vector<string> allPermutations(string s) {
    sort(s.begin(), s.end());  // 先排成字典序最小的排列
    vector<string> res;
    // 先存目前的排列，再換成字典序的下一個
    while (1) {
        res.push_back(s);
        if (!next_permutation(s.begin(), s.end())) break;  // 沒有下一個排列時回傳 false
    }
    return res;
}
```

## 遞迴：河內塔
`hanoi(n, 1, 3, 2, moves)` 把 n 個圓盤從 1 號柱移到 3 號柱，`moves` 依序存放每一步的起點柱與終點柱。
共 2^n-1 步，時間複雜度 O(2^n)，遞迴深度為 n。
```cpp
// 把 n 個圓盤從 from 移到 to，mid 是剩下的那根柱子
void hanoi(int n, int from, int to, int mid, vector<pair<int, int>>& moves) {
    if (n == 0) return;  // 沒有圓盤需要移動
    // 上面 n-1 個圓盤先從 from 移到 mid
    hanoi(n - 1, from, mid, to, moves);
    // 最大的圓盤從 from 移到 to
    moves.push_back({from, to});
    // 那 n-1 個圓盤再從 mid 移到 to
    hanoi(n - 1, mid, to, from, moves);
}
```

## 回溯：N 皇后
使用前設定 `n` 與 `board`，以 `col.assign(n, false)`、`d1.assign(2 * n - 1, false)`、`d2.assign(2 * n - 1, false)` 清空標記，`ans` 設為 0 後呼叫 `dfs(0)`。
往右下的斜線上 r-c 相同，加上 n-1 避免負數，往左下的斜線上 r+c 相同，兩個方向各有 2n-1 條斜線。
`board[r][c]` 為 `'*'` 的格子不能放皇后，沒有限制時把 `board` 設為全部是 `.` 的棋盤。
```cpp
int n;  // 棋盤大小
vector<string> board;  // board[r][c] 為 '*' 代表不能放皇后
vector<bool> col, d1, d2;  // 每一行、兩個方向的每一條斜線是否已有皇后
int ans = 0;

// 回溯，r 是現在要放皇后的列
void dfs(int r) {
    // n 列都放好就是一種放法
    if (r == n) {
        ans++;
        return;
    }
    for (int c = 0; c < n; c++) {
        // 不能放的格子，或同一行、同一條斜線上已有皇后，都跳過
        if (board[r][c] == '*') continue;
        if (col[c] || d1[r - c + n - 1] || d2[r + c]) continue;
        // 放下皇后，處理下一列
        col[c] = d1[r - c + n - 1] = d2[r + c] = true;
        dfs(r + 1);
        // 撤回皇后，換下一個位置
        col[c] = d1[r - c + n - 1] = d2[r + c] = false;
    }
}
```

## 網格 BFS 與方向陣列
`bfs(g, sr, sc)` 回傳從第 sr 列第 sc 行出發走到每一格的最少步數，走不到的格子為 -1，`g[r][c]` 為 `'#'` 代表牆，起點不可以是牆。
時間複雜度 O(nm · D)，D 是走法的種類數，也就是 `dr` 的長度。
`dr`、`dc` 預設為上下左右四個方向，換成騎士的 8 種跳法即可處理 Knight Moves Grid。
```cpp
// 方向陣列，第 d 種走法是列加 dr[d]、行加 dc[d]
vector<int> dr = {-1, 1, 0, 0};
vector<int> dc = {0, 0, -1, 1};

// 網格 BFS，回傳起點到每一格的最少步數，走不到為 -1
vector<vector<int>> bfs(const vector<string>& g, int sr, int sc) {
    int n = g.size(), m = g[0].size();
    vector<vector<int>> dist(n, vector<int>(m, -1));  // -1 代表還沒走過
    queue<pair<int, int>> q;
    dist[sr][sc] = 0;
    q.push({sr, sc});
    while (!q.empty()) {
        int r = q.front().first, c = q.front().second;
        q.pop();
        // 嘗試每一種走法，還沒走過的格子步數是目前這格加 1
        for (int d = 0; d < (int)dr.size(); d++) {
            int nr = r + dr[d], nc = c + dc[d];
            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;  // 超出邊界
            if (g[nr][nc] == '#' || dist[nr][nc] != -1) continue;  // 牆壁或已經走過
            dist[nr][nc] = dist[r][c] + 1;
            q.push({nr, nc});
        }
    }
    return dist;
}
```
