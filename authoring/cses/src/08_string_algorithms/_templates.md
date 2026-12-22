## Trie（陣列實作）
`insertWord(w)` 把只由小寫字母組成的單字 w 插入 Trie，`isWord(w)` 回傳 w 是否為插入過的完整單字，兩者的時間複雜度都是 O(|w|)。
`trie[v][c]` 是節點 v 沿字元 c 往下走的子節點編號，根節點的編號是 0，根不會是任何節點的子節點，因此用 0 代表子節點不存在。
節點數最多是單字總長度加 1，每個節點佔 26 個 `int`，總長度 10^6 時約 100 MB，可以先用 `trie.reserve` 預留空間，避免擴充時整批複製。
```cpp
// trie[v][c] 是節點 v 沿字元 c 往下走的子節點編號，0 代表不存在
vector<array<int, 26>> trie(1);  // 只有根節點 0，子節點編號全為 0
vector<bool> isEnd(1, false);  // 從根走到該節點的字串是否為完整單字

// 沿著單字的字元往下走，子節點不存在就新增
void insertWord(const string& w) {
    int v = 0;
    for (char ch : w) {
        int c = ch - 'a';
        if (trie[v][c] == 0) {
            trie[v][c] = trie.size();  // 新節點的編號是加入前的節點數
            trie.push_back(array<int, 26>());
            isEnd.push_back(false);
        }
        v = trie[v][c];
    }
    isEnd[v] = true;
}

// 從根沿著 w 往下走，走得完且停在單字結尾才是完整單字
bool isWord(const string& w) {
    int v = 0;
    for (char ch : w) {
        v = trie[v][ch - 'a'];
        if (v == 0) return false;  // 沒有任何單字以這段字串開頭
    }
    return isEnd[v];
}
```

## 字串雜湊
`Hash hs(s)` 以 O(n) 建好前綴雜湊後，`hs.get(l, r)` 以 O(1) 回傳子字串 s[l..r-1] 的雜湊值，模數是質數 2^61-1。
雜湊值不同代表內容一定不同，內容不同而雜湊值相同的機率不超過長度除以 2^61 左右，因此可以用比較整數取代逐字比較。
底數 `B` 在程式開始時隨機選取，判斷迴文時再對反轉後的字串建一個 `Hash`，需要單點修改時改用 BIT 維護每個字元乘上 B^i 的總和。
```cpp
const llt MOD = (1LL << 61) - 1;  // 質數 2^61 - 1
mt19937_64 rng(chrono::steady_clock::now().time_since_epoch().count());
const llt B = uniform_int_distribution<llt>(256, MOD - 1)(rng);  // 隨機底數，每次執行都不同

// 兩個小於 MOD 的數相乘可能超過 llt，先轉成 __int128 再取模
llt mul(llt a, llt b) {
    return (__int128)a * b % MOD;
}

// h[i] 是前 i 個字元的雜湊值，pw[i] 是 B 的 i 次方
struct Hash {
    vector<llt> h, pw;
    Hash(const string& s) {
        int n = s.size();
        h.assign(n + 1, 0);
        pw.assign(n + 1, 1);
        for (int i = 0; i < n; i++) {
            h[i + 1] = (mul(h[i], B) + s[i]) % MOD;  // 原本的值乘上 B 再加上新字元
            pw[i + 1] = mul(pw[i], B);
        }
    }
    // s[l..r-1] 的雜湊值，從 h[r] 扣掉前 l 個字元的貢獻 h[l] 乘上 B 的 r - l 次方
    llt get(int l, int r) {
        return (h[r] - mul(h[l], pw[r - l]) + MOD) % MOD;
    }
};
```

## 前綴函數與 KMP 比對
`prefixFunction(s)` 回傳前綴函數，`pi[i]` 是 s[0..i] 最長的 border 長度，border 是同時為前綴與後綴、但不是整段本身的字串，時間複雜度 O(n)。
`kmpSearch(t, p)` 回傳 p 在 t 中每次出現的開頭位置，出現的位置可以重疊，時間複雜度 O(n + m)，p 不可為空字串。
所有 border 的長度可由 `pi[n - 1]`、`pi[pi[n - 1] - 1]`、… 一路往回跳到 0 依序得到。
```cpp
// pi[i] 是 s[0..i] 最長的 border 長度
vector<int> prefixFunction(const string& s) {
    int n = s.size();
    vector<int> pi(n, 0);
    for (int i = 1; i < n; i++) {
        int j = pi[i - 1];
        // 無法延長就改試更短的 border，直到相等或 j 為 0
        while (j > 0 && s[i] != s[j]) j = pi[j - 1];
        if (s[i] == s[j]) j++;
        pi[i] = j;
    }
    return pi;
}

// 回傳 p 在 t 中每次出現的開頭位置
vector<int> kmpSearch(const string& t, const string& p) {
    vector<int> pi = prefixFunction(p), res;
    int n = t.size(), m = p.size();
    int j = 0;  // t 目前的結尾與 p 開頭相符的長度
    for (int i = 0; i < n; i++) {
        while (j > 0 && t[i] != p[j]) j = pi[j - 1];
        if (t[i] == p[j]) j++;
        // 完整相符一次，退到 pi[m - 1] 繼續掃描，重疊的出現也會找到
        if (j == m) {
            res.push_back(i - m + 1);
            j = pi[m - 1];
        }
    }
    return res;
}
```

## Z 演算法
`zFunction(s)` 回傳陣列 `z`，`z[i]` 是從位置 i 開始的後綴與整個字串的最長共同前綴長度，`z[0]` 規定為 0，時間複雜度 O(n)。
1 ≤ p < n 時，長度 p 的前綴是週期若且唯若 `z[p]` 等於 n - p，整個字串本身一定是週期。
找文字 t 中模式字串 `pat` 的出現位置時，對 `pat + "#" + t` 求 `z`，值等於 `pat.size()` 的位置就是一次出現。
```cpp
// z[i] 是從 i 開始的後綴與整個字串的最長共同前綴長度
vector<int> zFunction(const string& s) {
    int n = s.size();
    vector<int> z(n, 0);
    int l = 0, r = 0;  // [l, r) 是右端點最遠的相符區段，s[l..r-1] 與 s[0..r-l-1] 相同
    for (int i = 1; i < n; i++) {
        // i 在區段內時，至少與 z[i - l] 相同，但不超過區段右端
        if (i < r) z[i] = min(z[i - l], r - i);
        // 逐字元往後比對延長
        while (i + z[i] < n && s[z[i]] == s[i + z[i]]) z[i]++;
        // 右端點更遠就更新區段
        if (i + z[i] > r) {
            l = i;
            r = i + z[i];
        }
    }
    return z;
}
```

## 最小表示法
`minRotation(s)` 回傳字典序最小的旋轉的起點 i，該旋轉是 `(s + s).substr(i, n)`，時間複雜度 O(n)。
字串有週期時，多個起點會得到相同的最小旋轉，回傳其中任意一個。
```cpp
// 回傳字典序最小的旋轉的起點
int minRotation(const string& s) {
    int n = s.size();
    string t = s + s;  // 從 i 開始的旋轉就是 t[i..i+n-1]
    // i、j 是兩個候選起點，k 是兩個旋轉目前相同的長度
    int i = 0, j = 1, k = 0;
    while (i < n && j < n && k < n) {
        if (t[i + k] == t[j + k]) {
            k++;
            continue;
        }
        // 較大的一方與其後 k 個起點都不可能是答案，直接跳過
        if (t[i + k] > t[j + k]) i += k + 1;
        else j += k + 1;
        if (i == j) j++;  // 讓兩個候選起點保持不同
        k = 0;
    }
    return min(i, j);
}
```

## Manacher
`manacher(s)` 先在每兩個字元之間與頭尾插入 `#` 得到長度 2n+1 的字串 t，回傳 `p[i]`，也就是 t 中以位置 i 為中心的最長迴文從中心到一端的字元數，時間複雜度 O(n)。
`p[i] - 1` 是對應到原字串的迴文長度，這個迴文在原字串的起點是 `(i - p[i] + 1) / 2`，s 本身不可含有 `#`。
```cpp
// 回傳插入 # 之後，以每個位置為中心的最長迴文從中心到一端的字元數
vector<int> manacher(const string& s) {
    // 在每兩個字元之間與頭尾插入 #，偶數長度的迴文也會有一個位於 # 上的中心
    string t = "#";
    for (char c : s) {
        t += c;
        t += '#';
    }
    int m = t.size();
    vector<int> p(m);
    int l = 0, r = -1;  // 目前右端點最遠的已知迴文是 t[l..r]
    for (int i = 0; i < m; i++) {
        // 落在 [l, r] 之內時沿用對稱位置的結果，但不超出 r
        int k = 1;
        if (i <= r) k = min(p[l + r - i], r - i + 1);
        // 從下界繼續向兩側逐一比較
        while (i - k >= 0 && i + k < m && t[i - k] == t[i + k]) k++;
        p[i] = k;
        // 右端點超過 r 時更新 [l, r]
        if (i + k - 1 > r) {
            l = i - k + 1;
            r = i + k - 1;
        }
    }
    return p;
}
```

## AC 自動機
依序呼叫 `insertPattern` 插入所有模式字串並記下回傳的結尾節點，再呼叫 `build()` 計算失配指標 `fail` 並補齊轉移 `go`，時間複雜度 O(26L)，L 是模式字串的總長度。
`countVisits(s)` 掃描 s 並沿失配指標由深到淺累加，回傳的 `counter[endNode]` 就是該模式字串在 s 中出現的次數，時間複雜度 O(n + L)。
求「是否出現」時把累加改成標記，求「最早出現位置」時把累加改成取最小值，處理順序相同。
```cpp
// go[v][c] 建 Trie 時是子節點編號，0 代表不存在，build 之後是節點 v 讀入字元 c 後到達的節點
vector<array<int, 26>> go(1);  // 只有根節點 0
vector<int> fail, order;  // 失配指標，以及由淺到深的 BFS 順序

// 插入模式字串，回傳最後一個字元所在的節點
int insertPattern(const string& p) {
    int v = 0;
    for (char ch : p) {
        int c = ch - 'a';
        if (go[v][c] == 0) {
            go[v][c] = go.size();  // 新節點的編號是加入前的節點數
            go.push_back(array<int, 26>());
        }
        v = go[v][c];
    }
    return v;
}

// 由淺到深 BFS，計算失配指標並補齊轉移，order 同時當作佇列
void build() {
    fail.assign(go.size(), 0);  // 根的子節點的失配指標指向根
    order.clear();
    for (int c = 0; c < 26; c++) {
        if (go[0][c] != 0) order.push_back(go[0][c]);
    }
    for (int i = 0; i < (int)order.size(); i++) {
        int v = order[i];
        for (int c = 0; c < 26; c++) {
            int u = go[v][c];
            if (u == 0) {
                go[v][c] = go[fail[v]][c];  // 沒有子節點，沿用失配指標所指節點的轉移
            } else {
                fail[u] = go[fail[v]][c];  // u 的真後綴是 v 的真後綴接上 c
                order.push_back(u);
            }
        }
    }
}

// 掃描 s，counter[v] 是沿失配指標累加後經過節點 v 的位置個數
vector<int> countVisits(const string& s) {
    vector<int> counter(go.size(), 0);
    int v = 0;
    for (char ch : s) {
        v = go[v][ch - 'a'];
        counter[v]++;
    }
    // 由深到淺處理節點，把次數沿失配指標往回累加
    for (int i = (int)order.size() - 1; i >= 0; i--) {
        int u = order[i];
        counter[fail[u]] += counter[u];
    }
    return counter;
}
```

## 後綴數組與 LCP
`suffixArray(s)` 以倍增法加上計數排序建立後綴數組，`sa[i]` 是第 i 小的後綴的起點，時間複雜度 O(n log n)，s 不可為空字串。
`lcpArray(s, sa)` 以 Kasai 演算法回傳 `lcp`，`lcp[i]` 是 `sa[i - 1]` 與 `sa[i]` 兩個後綴的最長共同前綴長度，`lcp[0]` 為 0，時間複雜度 O(n)。
相異子字串的個數是 n(n+1)/2 減去所有 `lcp[i]` 的總和，最大約 5·10^9，需使用 `llt`。
```cpp
// 倍增法建後綴數組，sa[i] 是第 i 小的後綴的起點，rk[p] 是後綴 p 的名次
vector<int> suffixArray(const string& s) {
    int n = s.size();
    vector<int> sa(n), rk(n), tmp(n), order(n);
    // 第一輪只看第一個字元
    iota(sa.begin(), sa.end(), 0);
    sort(sa.begin(), sa.end(), [&](int a, int b) { return s[a] < s[b]; });
    rk[sa[0]] = 0;
    for (int i = 1; i < n; i++) rk[sa[i]] = rk[sa[i - 1]] + (s[sa[i - 1]] < s[sa[i]]);
    // 名次還有重複時把比較長度 len 加倍，依數對 (rk[p], rk[p + len]) 重新排序
    for (int len = 1; rk[sa[n - 1]] < n - 1; len *= 2) {
        // 先依第二關鍵字排序，沒有後半段的後綴最小，其餘照上一輪 sa 的順序
        int m = 0;
        for (int p = n - len; p < n; p++) order[m++] = p;
        for (int i = 0; i < n; i++) {
            if (sa[i] >= len) order[m++] = sa[i] - len;
        }
        // 再依第一關鍵字做穩定的計數排序，由後往前放入
        vector<int> counter(n, 0);
        for (int p = 0; p < n; p++) counter[rk[p]]++;
        for (int x = 1; x < n; x++) counter[x] += counter[x - 1];
        for (int i = n - 1; i >= 0; i--) sa[--counter[rk[order[i]]]] = order[i];
        // 兩個關鍵字都相同的後綴才給相同名次
        tmp[sa[0]] = 0;
        for (int i = 1; i < n; i++) {
            int a = sa[i - 1], b = sa[i];
            int ra = -1, rb = -1;  // 沒有後半段視為最小
            if (a + len < n) ra = rk[a + len];
            if (b + len < n) rb = rk[b + len];
            tmp[b] = tmp[a] + (rk[a] != rk[b] || ra != rb);
        }
        rk = tmp;
    }
    return sa;
}

// Kasai 演算法，lcp[i] 是 sa[i - 1] 與 sa[i] 的最長共同前綴長度
vector<int> lcpArray(const string& s, const vector<int>& sa) {
    int n = s.size();
    vector<int> rk(n), lcp(n, 0);
    for (int i = 0; i < n; i++) rk[sa[i]] = i;
    int h = 0;  // 目前後綴與前一名後綴的 LCP
    for (int p = 0; p < n; p++) {
        if (rk[p] == 0) {  // 名次 0 的後綴沒有前一名
            h = 0;
            continue;
        }
        int q = sa[rk[p] - 1];  // 排在後綴 p 前一名的後綴
        while (p + h < n && q + h < n && s[p + h] == s[q + h]) h++;
        lcp[rk[p]] = h;
        if (h > 0) h--;  // 後綴 p + 1 與其前一名至少有 h - 1 個共同字元
    }
    return lcp;
}
```
