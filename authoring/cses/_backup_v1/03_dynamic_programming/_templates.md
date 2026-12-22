## 0/1 背包（一維陣列由大到小更新）
每個物品最多選一次，回傳的 `dp[j]` 是總重量不超過 j 時的最大總價值，時間複雜度 O(n · `cap`)，用於 Book Shop。
容量迴圈必須由大到小，改成由小到大就變成完全背包。計算總和恰好為 j 的方法數時，初始值改成只有 `dp[0] = 1`，並把取最大值改成相加後取模，用於 Two Sets II。Money Sums 則改用 `vector<bool>` 記錄能否湊出。
```cpp
// w[i] 與 v[i] 是第 i 個物品的重量與價值，dp[j] 是總重量不超過 j 時的最大總價值
vector<llt> knapsack01(const vector<int>& w, const vector<int>& v, int cap) {
    vector<llt> dp(cap + 1, 0);
    for (int i = 0; i < (int)w.size(); i++) {
        // j 由大到小，dp[j - w[i]] 仍是加入第 i 個物品之前的值，每個物品最多選一次
        for (int j = cap; j >= w[i]; j--) {
            dp[j] = max(dp[j], dp[j - w[i]] + v[i]);
        }
    }
    return dp;
}
```

## 完全背包：最少枚數、組合數與排列數
每種硬幣可以使用無限多次，面額互不相同，三個函式的時間複雜度都是 O(nx)。`minCoins` 回傳湊出 x 的最少枚數，湊不出來時回傳 -1，用於 Minimizing Coins。
`countCombinations` 硬幣在外層，計算不計順序的組合數，用於 Coin Combinations II。`countSequences` 金額在外層，順序不同的湊法視為不同，用於 Coin Combinations I。
`INF` 取 10^9，`INF + 1` 仍在 `int` 範圍內而且大於 `INF`，取最小值時不會把湊不出來的金額誤當成湊得出來。
```cpp
const int INF = 1e9;
const int MOD = 1e9 + 7;

// 湊出 x 的最少枚數，湊不出來時回傳 -1
int minCoins(const vector<int>& c, int x) {
    vector<int> dp(x + 1, INF);
    dp[0] = 0;
    for (int i = 0; i < (int)c.size(); i++) {
        // s 由小到大，dp[s - c[i]] 可能已用過第 i 種硬幣，因此可以重複使用
        for (int s = c[i]; s <= x; s++) dp[s] = min(dp[s], dp[s - c[i]] + 1);
    }
    if (dp[x] == INF) return -1;
    return dp[x];
}

// 不計順序的組合數，硬幣在外層，每種組合只依照面額的順序被算到一次
llt countCombinations(const vector<int>& c, int x) {
    vector<llt> dp(x + 1, 0);
    dp[0] = 1;
    for (int i = 0; i < (int)c.size(); i++) {
        for (int s = c[i]; s <= x; s++) dp[s] = (dp[s] + dp[s - c[i]]) % MOD;
    }
    return dp[x];
}

// 順序不同視為不同的湊法數，金額在外層，依最後一枚硬幣分類
llt countSequences(const vector<int>& c, int x) {
    vector<llt> dp(x + 1, 0);
    dp[0] = 1;
    for (int s = 1; s <= x; s++) {
        for (int i = 0; i < (int)c.size(); i++) {
            if (c[i] <= s) dp[s] = (dp[s] + dp[s - c[i]]) % MOD;
        }
    }
    return dp[x];
}
```

## 編輯距離（滾動陣列）
回傳把 s 轉換成 t 的最少操作次數，操作是新增、刪除或替換一個字元，用於 Edit Distance。
時間複雜度 O(nm)，只保留上一列與目前這一列，空間 O(m)。需要還原操作過程時，改為保留完整的二維表格。
```cpp
int editDistance(const string& s, const string& t) {
    int n = s.size(), m = t.size();
    // prev 是第 i-1 列，cur 是第 i 列，s 是空字串時只能逐一新增
    vector<int> prev(m + 1), cur(m + 1);
    for (int j = 0; j <= m; j++) prev[j] = j;
    for (int i = 1; i <= n; i++) {
        cur[0] = i;  // t 是空字串時只能逐一刪除
        for (int j = 1; j <= m; j++) {
            // 刪除 s 的第 i 個字元，或新增 t 的第 j 個字元
            cur[j] = min(prev[j], cur[j - 1]) + 1;
            // 兩個字元互相對應，不同時需要替換一次
            cur[j] = min(cur[j], prev[j - 1] + (s[i - 1] != t[j - 1]));
        }
        swap(prev, cur);  // 算完的這一列成為下一輪的上一列
    }
    return prev[m];
}
```

## LCS 與還原一組解
回傳 a 與 b 的一組最長共同子序列，長度就是回傳值的 `size()`，時間與空間複雜度都是 O(nm)，用於 Longest Common Subsequence。
往回走需要完整的表格，因此不能改成滾動陣列。兩個方向的值相等時任選一個方向都正確，不同的選法可能得到不同的解。
```cpp
vector<int> lcs(const vector<int>& a, const vector<int>& b) {
    int n = a.size(), m = b.size();
    // dp[i][j] 是 a 的前 i 個與 b 的前 j 個元素的最長共同子序列長度
    vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));
    for (int i = 1; i <= n; i++) {
        for (int j = 1; j <= m; j++) {
            if (a[i - 1] == b[j - 1]) dp[i][j] = dp[i - 1][j - 1] + 1;
            else dp[i][j] = max(dp[i - 1][j], dp[i][j - 1]);
        }
    }
    // 從 (n, m) 往回走，記錄互相配對的元素
    vector<int> seq;
    int i = n, j = m;
    while (i > 0 && j > 0) {
        if (a[i - 1] == b[j - 1]) {
            seq.push_back(a[i - 1]);
            i--;
            j--;
        } else if (dp[i - 1][j] >= dp[i][j - 1]) {
            i--;
        } else {
            j--;
        }
    }
    reverse(seq.begin(), seq.end());  // 往回走得到的順序是由後往前
    return seq;
}
```

## LIS（二分搜維護最小結尾）
回傳最長嚴格遞增子序列的長度，時間複雜度 O(n log n)，用於 Increasing Subsequence。
求最長非遞減子序列時，把 `lower_bound` 改成 `upper_bound`。`tail` 只保證每個長度的最小結尾正確，本身不一定是原陣列的子序列。
```cpp
int lis(const vector<int>& a) {
    // tail[k] 是長度為 k+1 的遞增子序列之中最小的結尾
    vector<int> tail;
    for (int x : a) {
        // 第一個大於等於 x 的位置，相等的值也要覆蓋
        auto it = lower_bound(tail.begin(), tail.end(), x);
        if (it == tail.end()) tail.push_back(x);
        else *it = x;
    }
    return tail.size();
}
```

## 加權區間排程
第 i 個區間是 [`a[i]`, `b[i]`]，報酬為 `p[i]`，回傳互不重疊的區間的最大報酬總和，時間複雜度 O(n log n)，用於 Projects。
端點相同也算重疊。若結束時刻等於另一個區間的開始時刻不算重疊，把 `lower_bound` 改成 `upper_bound`。
```cpp
llt maxProfit(const vector<int>& a, const vector<int>& b, const vector<int>& p) {
    int n = a.size();
    // 每個區間存成結束、開始、報酬，排序時先比結束
    vector<array<int, 3>> proj(n);
    for (int i = 0; i < n; i++) proj[i] = {b[i], a[i], p[i]};
    sort(proj.begin(), proj.end());
    vector<int> ends(n);
    for (int i = 0; i < n; i++) ends[i] = proj[i][0];
    // dp[i] 是只考慮排序後前 i 個區間時的最大報酬
    vector<llt> dp(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        // 結束小於這個區間開始的區間個數
        int j = lower_bound(ends.begin(), ends.end(), proj[i - 1][1]) - ends.begin();
        // 不選第 i 個區間，或選它並接在前 j 個區間的最佳解之後
        dp[i] = max(dp[i - 1], dp[j] + proj[i - 1][2]);
    }
    return dp[n];
}
```

## 數位 DP（記憶化搜尋）
`countUpTo(N)` 回傳 0 到 N 之間相鄰位數都不相同的整數個數，a 到 b 的答案是 `countUpTo(b) - countUpTo(a - 1)`，用於 Counting Numbers。
只有不貼著上限且已開始的狀態寫入 `memo`，每次呼叫 `countUpTo` 都重新初始化。時間複雜度約 O(位數 × 10 × 10)。
換成其他位數條件時，調整 `prev` 記錄的資訊與迴圈內的判斷。
```cpp
string s;  // 上限 N 的十進位字串
vector<vector<llt>> memo;  // memo[pos][prev]，只記錄不貼著上限且已開始的狀態

// 從第 pos 位填到最後，prev 是前一位，tight 代表前面都與上限相同，started 代表已出現非 0 的位數
llt dfs(int pos, int prev, bool tight, bool started) {
    if (pos == (int)s.size()) return 1;  // 填完所有位數，得到一個合法的數
    if (!tight && started && memo[pos][prev] != -1) return memo[pos][prev];
    // 貼著上限時這一位最多填到 s[pos]，否則可以填到 9
    int up = 9;
    if (tight) up = s[pos] - '0';
    llt res = 0;
    for (int d = 0; d <= up; d++) {
        if (started && d == prev) continue;  // 已開始後不能與前一位相同
        res += dfs(pos + 1, d, tight && d == up, started || d != 0);
    }
    if (!tight && started) memo[pos][prev] = res;
    return res;
}

// 0 到 N 之間相鄰位數都不相同的整數個數，N 為負數時回傳 0
llt countUpTo(llt N) {
    if (N < 0) return 0;
    s = to_string(N);
    memo.assign(s.size(), vector<llt>(10, -1));  // 位數不同時 memo 的意義不同，每次重新初始化
    return dfs(0, 0, true, false);
}
```

## 輪廓線 DP（骨牌鋪法數）
回傳用 1×2 與 2×1 骨牌鋪滿 n 列 m 行方格表的方法數對 10^9+7 取模的結果，時間複雜度 O(nm · 2^n)，用於 Counting Tilings。
狀態有 2^n 個，n 應取方格表較短的一邊。逐格處理，行由左到右、同一行由上到下。
```cpp
const int MOD = 1e9 + 7;

llt countTilings(int n, int m) {
    // dp[mask] 是輪廓線狀態為 mask 的鋪法數，第 k 個位元代表輪廓線上第 k 列那一格是否已被覆蓋
    vector<llt> dp(1 << n, 0), ndp(1 << n);
    dp[0] = 1;
    for (int j = 0; j < m; j++) {
        for (int i = 0; i < n; i++) {
            fill(ndp.begin(), ndp.end(), 0);
            for (int mask = 0; mask < (1 << n); mask++) {
                if (dp[mask] == 0) continue;  // 沒有鋪法的狀態不必轉移
                if (mask & (1 << i)) {
                    // 目前這格已被覆蓋，位元改為代表右邊一格，右邊一格尚未覆蓋
                    int nxt = mask ^ (1 << i);
                    ndp[nxt] = (ndp[nxt] + dp[mask]) % MOD;
                    continue;
                }
                // 橫放，蓋住目前這格與右邊一格，右邊需要還有一行
                if (j + 1 < m) {
                    int nxt = mask | (1 << i);
                    ndp[nxt] = (ndp[nxt] + dp[mask]) % MOD;
                }
                // 直放，蓋住目前這格與下面一格，下面一格必須尚未覆蓋
                if (i + 1 < n && !(mask & (1 << (i + 1)))) {
                    int nxt = mask | (1 << (i + 1));
                    ndp[nxt] = (ndp[nxt] + dp[mask]) % MOD;
                }
            }
            swap(dp, ndp);
        }
    }
    return dp[0];  // 輪廓線位於方格表右側之外，不能有任何一格被覆蓋
}
```
