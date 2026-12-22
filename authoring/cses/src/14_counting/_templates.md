## 巴斯卡三角形
`pascal(N)` 回傳 (N+1)×(N+1) 的表格，第 i 列第 j 項是 C(i, j) 除以 `MOD` 的餘數，j > i 時為 0，時間與空間複雜度都是 O(N^2)，用於 Empty String、Counting Permutations、Grid Completion 與 Tournament Graph Distribution。
全程只用加法，不需要模反元素，模數不是質數時也能使用。N = 5000 時表格約 2.5·10^7 格、200 MB，此時改用下一個模板，或像 Functional Graph Distribution 只保留一列並由右往左更新。
```cpp
const int MOD = 1e9 + 7;

// 巴斯卡三角形，C[i][j] 是 C(i, j) 除以 MOD 的餘數
vector<vector<llt>> pascal(int N) {
    vector<vector<llt>> C(N + 1, vector<llt>(N + 1, 0));
    for (int i = 0; i <= N; i++) {
        C[i][0] = 1;
        // 第 i 個物品選或不選兩種情況
        for (int j = 1; j <= i; j++) C[i][j] = (C[i - 1][j - 1] + C[i - 1][j]) % MOD;
    }
    return C;
}
```

## 階乘、反階乘與二項式係數
先呼叫 `initFact(N)` 預處理 0! 到 N! 與它們的模反元素，之後 `C(n, k)` 以 O(1) 回傳 C(n, k) 除以 `MOD` 的餘數，n 不可超過 N，k 不在 0 到 n 之間時回傳 0，用於 Grid Paths II、Counting Sequences、Counting Reorders 與 Raab Game II。
預處理只對 N! 做一次快速冪，其餘的反階乘由 1/(i-1)! = i/i! 由大到小推出，總時間複雜度 O(N + log MOD)，`MOD` 必須是質數，而且 N 必須小於 `MOD`。
多重集合的排列數 K!/(k_1!·k_2!·…·k_r!) 寫成 `fact[K]` 依序乘上每個 `invFact[k_i]`，每次相乘後立即取模。
```cpp
const int MOD = 1e9 + 7;
vector<llt> fact, invFact;  // fact[i] 是 i! 除以 MOD 的餘數，invFact[i] 是它的模反元素

// 快速冪，回傳 a^b 除以 MOD 的餘數
llt power(llt a, llt b) {
    llt result = 1;
    a %= MOD;
    while (b > 0) {
        if (b & 1) result = result * a % MOD;  // b 目前的最低位是 1 時乘進答案
        a = a * a % MOD;
        b >>= 1;
    }
    return result;
}

// 預處理 0! 到 N! 與它們的模反元素
void initFact(int N) {
    fact.assign(N + 1, 1);
    invFact.assign(N + 1, 1);
    for (int i = 1; i <= N; i++) fact[i] = fact[i - 1] * i % MOD;
    // 費馬小定理求 N! 的模反元素，再由大到小推出其餘的值
    invFact[N] = power(fact[N], MOD - 2);
    for (int i = N; i > 0; i--) invFact[i - 1] = invFact[i] * i % MOD;  // 1 / (i-1)! = i / i!
}

// 二項式係數 C(n, k) 除以 MOD 的餘數
llt C(int n, int k) {
    if (k < 0 || k > n) return 0;
    return fact[n] * invFact[k] % MOD * invFact[n - k] % MOD;
}
```

## 帶障礙的格子路徑
`countPaths(H, W, traps)` 回傳從 (1, 1) 走到 (H, W)、每一步往下或往右、不經過任何障礙的路徑數除以 `MOD` 的餘數，呼叫前需先執行 `initFact(H + W)`，用於 Grid Paths II。
依列再依行排序障礙後，`dp[i]` 以「全部路徑減去第一個經過的障礙是 j 的路徑」求出，終點當成最後一個點，時間複雜度 O(m^2 + H + W)，m 是障礙數，障礙的座標不可重複。
片段內含與上一個模板相同的 `MOD`、`fact`、`invFact`、`power` 與 `initFact`，兩個模板一起使用時只需保留一份。
```cpp
const int MOD = 1e9 + 7;
vector<llt> fact, invFact;  // fact[i] 是 i! 除以 MOD 的餘數，invFact[i] 是它的模反元素

// 快速冪，回傳 a^b 除以 MOD 的餘數
llt power(llt a, llt b) {
    llt result = 1;
    a %= MOD;
    while (b > 0) {
        if (b & 1) result = result * a % MOD;  // b 目前的最低位是 1 時乘進答案
        a = a * a % MOD;
        b >>= 1;
    }
    return result;
}

// 預處理 0! 到 N! 與它們的模反元素
void initFact(int N) {
    fact.assign(N + 1, 1);
    invFact.assign(N + 1, 1);
    for (int i = 1; i <= N; i++) fact[i] = fact[i - 1] * i % MOD;
    invFact[N] = power(fact[N], MOD - 2);
    for (int i = N; i > 0; i--) invFact[i - 1] = invFact[i] * i % MOD;  // 1 / (i-1)! = i / i!
}

// 從 (y1, x1) 走到 (y2, x2) 的路徑數，需要往上或往左時為 0
llt paths(int y1, int x1, int y2, int x2) {
    int dy = y2 - y1, dx = x2 - x1;
    if (dy < 0 || dx < 0) return 0;
    // 共走 dy + dx 步，從中選 dy 步往下
    return fact[dy + dx] * invFact[dy] % MOD * invFact[dx] % MOD;
}

// 從 (1, 1) 走到 (H, W) 且不經過任何障礙的路徑數
llt countPaths(int H, int W, vector<pair<int, int>> traps) {
    // 依列再依行排序，可能先經過的障礙都排在前面
    sort(traps.begin(), traps.end());
    traps.push_back({H, W});  // 終點當成最後一個點，它的 dp 值就是答案
    int m = traps.size();
    // dp[i] 是從起點走到點 i、途中不經過其他障礙的路徑數
    vector<llt> dp(m);
    for (int i = 0; i < m; i++) {
        dp[i] = paths(1, 1, traps[i].first, traps[i].second);
        // 扣掉第一個經過的障礙是 j 的路徑，相減後加 MOD 避免負數
        for (int j = 0; j < i; j++) {
            llt bad = dp[j] * paths(traps[j].first, traps[j].second, traps[i].first, traps[i].second) % MOD;
            dp[i] = (dp[i] - bad + MOD) % MOD;
        }
    }
    return dp[m - 1];
}
```

## 柱狀高度的長方形計數
`h[j]` 是第 j 行從目前這一列往上連續符合條件的格數，可以是 0，回傳的 `f[j]` 是右下角在這一列第 j 行、每一格都符合條件的長方形個數，時間複雜度 O(n)，用於 Filled Subgrid Count II。
逐列更新 `h` 後各呼叫一次並把 `f` 全部加總，即可在 O(n^2) 內數完 n×n 方格中所有符合條件的長方形。依字母分開計數時，字母改變的位置要切成不同的段分別處理，題解的做法是在同一個迴圈裡清空堆疊。
```cpp
// f[j] 是 l 從 0 到 j 的 min(h[l..j]) 總和，也就是右下角在第 j 行的長方形個數
vector<llt> rectanglesEndingAt(const vector<int>& h) {
    int n = h.size();
    vector<llt> f(n);
    vector<int> st;  // 單調堆疊，存行索引，由底到頂高度嚴格遞增
    for (int j = 0; j < n; j++) {
        // 彈出高度不小於 h[j] 的行，留在頂端的是左邊最近一個更矮的行 p
        while (!st.empty() && h[st.back()] >= h[j]) st.pop_back();
        // 左邊界超過 p 時高度上限都是 h[j]，不超過 p 時與右下角在 p 的情況相同
        if (st.empty()) f[j] = 1LL * h[j] * (j + 1);
        else f[j] = f[st.back()] + 1LL * h[j] * (j - st.back());
        st.push_back(j);
    }
    return f;
}
```

## OR 包含全部位元的區間數
`countFullOr(m, full)` 回傳有多少個區間 [l, r] 的 OR 包含 `full` 的全部位元，時間複雜度 O(n)，用於 All Letter Subgrid Count II 固定上下邊界後的一維問題。
OR 沒有反運算，左端點右移時無法扣除離開的元素，因此把目前的區間切成兩段，左段事先算好後綴 OR，右段只累積一個值，每個位置最多被重新計算一次。
條件在區間變長時仍然成立就能套用同樣的寫法，例如把 `|` 換成 `__gcd` 計算最大公因數為 1 的區間數，判斷條件也要一併修改。
```cpp
// 有多少個區間 [l, r] 的 OR 包含 full 的全部位元
llt countFullOr(const vector<int>& m, int full) {
    int n = m.size();
    vector<int> suf(n);
    llt ans = 0;
    // 區間 [p, r] 分成左段 [p, mid] 與右段 [mid + 1, r]
    // suf[x] 是 m[x] 到 m[mid] 的 OR，right 是右段的 OR
    int p = 0, mid = -1, right = 0;
    for (int r = 0; r < n; r++) {
        right |= m[r];
        // [p, r] 包含全部位元時，左端點 p 往右移
        while (p <= r) {
            // 左段用完，把 [p, r] 當成新的左段，重新計算後綴 OR
            if (p > mid) {
                mid = r;
                suf[r] = m[r];
                for (int x = r - 1; x >= p; x--) suf[x] = suf[x + 1] | m[x];
                right = 0;
            }
            if (((suf[p] | right) & full) != full) break;
            p++;
        }
        // 左端點 0 到 p - 1 都包含全部位元
        ans += p;
    }
    return ans;
}
```

## 兩端長度上限的配對計數
`countPairs(a, b)` 回傳有多少對位置 p ≤ q 同時滿足 q - p + 1 ≤ a[p] 與 q - p + 1 ≤ b[q]，a 與 b 的值介於 1 到 n，時間複雜度 O(n log n)，對應 Border Subgrid Count I 沿每條對角線的計數，a 是左上角的邊長上限，b 是右下角的邊長上限。
由小到大掃描 q，p 在位置 p + a[p] 失效，失效時加入 BIT，候選範圍內的個數扣掉其中已失效的個數即為以 q 結尾的配對數。
Border Subgrid Count I 的題解為了速度，把 BIT 換成每 64 個位置一段、每 8 段一組的分塊位元集合，標記與查詢都是常數時間，整題的時間由 O(n^2 log n) 降為 O(n^2)。計數邏輯不變，在 BIT 加一對應題解的 `mark(p)`，前綴查詢對應 `before(L)`，位置數不超過 4096 時可以直接替換。
```cpp
// 有多少對 p ≤ q 滿足 q - p + 1 ≤ a[p] 且 q - p + 1 ≤ b[q]
llt countPairs(const vector<int>& a, const vector<int>& b) {
    int n = a.size();
    vector<int> bit(n + 1, 0);  // BIT，索引 p + 1 記錄 p 是否已失效
    vector<int> head(n + 1, -1), nxt(n);  // 以陣列模擬鏈結串列，記錄在每個位置失效的 p
    int total = 0;  // 已失效的 p 的個數
    llt ans = 0;
    for (int q = 0; q < n; q++) {
        // 在 q 失效的 p 加入 BIT
        for (int p = head[q]; p != -1; p = nxt[p]) {
            for (int i = p + 1; i <= n; i += i & -i) bit[i]++;
            total++;
        }
        // q 當左端時最遠延伸到 q + a[q] - 1，因此在 q + a[q] 失效
        if (q + a[q] < n) {
            nxt[q] = head[q + a[q]];
            head[q + a[q]] = q;
        }
        // 候選的 p 是 lo 到 q，扣掉其中已失效的個數
        int lo = max(0, q - b[q] + 1);
        int before = 0;  // 小於 lo 且已失效的 p 的個數
        for (int i = lo; i > 0; i -= i & -i) before += bit[i];
        ans += (q - lo + 1) - (total - before);
    }
    return ans;
}
```

## 逆序對數量的分布
`inversionDistribution(n, K)` 回傳長度 K + 1 的陣列，第 j 項是 1 到 n 的排列中恰有 j 個逆序對的個數除以 `MOD` 的餘數，時間複雜度 O(nK)，用於 Permutation Inversions。
由小到大插入數字 i，右邊有 t 個數就多 t 個逆序對，新的第 j 項是舊陣列連續 i 項的總和，以滑動視窗維護即可 O(1) 算出每一項，兩個陣列輪流使用。
```cpp
const int MOD = 1e9 + 7;

// dp[j] 是 1 到 n 的排列中恰有 j 個逆序對的個數
vector<int> inversionDistribution(int n, int K) {
    vector<int> dp(K + 1, 0), ndp(K + 1, 0);
    dp[0] = 1;  // 只有數字 1 的排列沒有逆序對
    for (int i = 2; i <= n; i++) {
        // 1 到 i 的排列最多 i(i-1)/2 個逆序對，更後面的項從未寫入而保持 0
        int top = min<llt>(K, 1LL * i * (i - 1) / 2);
        // 插入 i 時右邊有 t 個數就多 t 個逆序對，ndp[j] 是 dp[j - i + 1..j] 的總和
        int window = 0;  // 滑動視窗內 dp 值的總和
        for (int j = 0; j <= top; j++) {
            window += dp[j];
            if (window >= MOD) window -= MOD;
            if (j >= i) {
                window -= dp[j - i];
                if (window < 0) window += MOD;
            }
            ndp[j] = window;
        }
        swap(dp, ndp);  // 只交換內部指標，不複製元素
    }
    return dp;
}
```

## 第一類 Stirling 數與 Eulerian 數
`stirlingFirst(n)` 回傳 s(n, 0) 到 s(n, n)，s(n, k) 是 n 個元素恰好形成 k 個環的排列數。`eulerian(n)` 回傳長度 n + 1 的陣列，第 k 項是 1 到 n 的排列中恰有 k 個遞增段的個數，n 至少為 1。
兩者都以插入法逐列推出並只保留一列，k 由大到小更新，時間複雜度 O(n^2)、空間 O(n)，用於 Functional Graph Distribution 與 Collecting Numbers Distribution。
需要每一列的值時，在外層迴圈每一輪結束後讀取陣列，例如 Functional Graph Distribution 把每一列乘上權重後累加。
```cpp
const int MOD = 1e9 + 7;

// s[k] 是 n 個元素恰好形成 k 個環的排列數
vector<llt> stirlingFirst(int n) {
    vector<llt> s(n + 1, 0);
    s[0] = 1;  // 空排列的環數為 0
    for (int j = 1; j <= n; j++) {
        // 第 j 個元素自成一個環，或接在前 j - 1 個元素之一的後面
        for (int k = j; k >= 1; k--) s[k] = (s[k - 1] + (j - 1) * s[k]) % MOD;
        s[0] = 0;  // j ≥ 1 時沒有環數為 0 的排列
    }
    return s;
}

// e[k] 是 1 到 n 的排列中恰有 k 個遞增段的個數
vector<llt> eulerian(int n) {
    vector<llt> e(n + 1, 0);
    e[1] = 1;  // 只有數字 1 的排列是 1 段
    for (int m = 2; m <= n; m++) {
        // 插在 k 個段尾之後段數不變，從 k - 1 段出發時有 m - k + 1 個空隙會多出一段
        for (int k = m; k >= 1; k--) e[k] = (k * e[k] + (m - k + 1) * e[k - 1]) % MOD;
    }
    return e;
}
```
