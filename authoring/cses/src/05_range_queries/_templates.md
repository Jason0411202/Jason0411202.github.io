## 座標壓縮
`compress(v)` 回傳 v 排序並去除重複後的陣列 `vals`，`getId(vals, x)` 回傳 x 在 `vals` 中的名次，名次從 0 開始，排序 O(n log n)，每次查名次 O(log n)。
用於值最大到 10^9、無法直接當作陣列索引的情況，名次保持原本的大小順序，搭配索引從 1 開始的 BIT 時把名次加一。
值落在 [a, b] 內的名次，是從 a 的 `lower_bound` 位置到 b 的 `upper_bound` 位置的前一格，a、b 本身不需要出現在 `vals` 中。
```cpp
// 排序並去除重複，vals[i] 是第 i 小的值
vector<int> compress(vector<int> vals) {
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    return vals;
}

// x 在 vals 中的名次，從 0 開始，x 必須出現在 vals 中
int getId(const vector<int>& vals, int x) {
    return lower_bound(vals.begin(), vals.end(), x) - vals.begin();
}
```

## 稀疏表（區間最小值）
`build(a)` 以索引從 1 開始的陣列 a 建表，`a[0]` 不使用，之後 `query(l, r)` 回傳區間 [l, r] 的最小值，建表 O(n log n)，查詢 O(1)。
查詢用兩段長度 2^k、可以重疊的區間蓋住 [l, r]，只適用於重疊不影響答案的運算，例如最小值、最大值、gcd，總和不能這樣查詢。
陣列建表後不能修改，`__lg(x)` 是 GCC 內建函式，回傳 x 的二進位最高位 1 的位置。
```cpp
vector<vector<int>> sp;  // sp[j][i] 是從位置 i 開始、長度 2^j 的區間最小值

// 以索引從 1 開始的陣列 a 建表，a[0] 不使用
void build(const vector<int>& a) {
    int n = (int)a.size() - 1;
    int K = __lg(n) + 1;  // 長度 2^j 不超過 n，j 從 0 到 __lg(n)
    sp.assign(K, vector<int>(n + 1));
    sp[0] = a;
    // 長度 2^j 的區間切成前後兩段長度 2^(j-1) 的區間
    for (int j = 1; j < K; j++) {
        for (int i = 1; i + (1 << j) - 1 <= n; i++) {
            sp[j][i] = min(sp[j - 1][i], sp[j - 1][i + (1 << (j - 1))]);
        }
    }
}

// 區間 [l, r] 的最小值，取 2^k ≤ 區間長度的最大 k，用兩段長度 2^k 的區間蓋住 [l, r]
int query(int l, int r) {
    int k = __lg(r - l + 1);
    return min(sp[k][l], sp[k][r - (1 << k) + 1]);
}
```

## BIT（單點加值、區間求和）
使用前設定 `n` 並執行 `bit.assign(n + 1, 0)`，`add(k, delta)` 把位置 k 加上 delta，`sum(k)` 回傳前 k 個數的總和，`rangeSum(a, b)` 回傳區間 [a, b] 的總和，每次操作 O(log n)。
索引必須從 1 開始，位置 0 的 lowbit 為 0，在位置 0 呼叫 `add` 會陷入無窮迴圈。
區間加值、單點查詢時改對差分建 BIT，[a, b] 加上 u 為 `add(a, u)` 與 `add(b + 1, -u)`，第 k 個數等於初始值加上 `sum(k)`。
```cpp
int n;
vector<llt> bit;  // bit[k] 存放位置 k - (k & -k) + 1 到 k 的總和，索引從 1 開始

// 位置 k 加上 delta，往後更新所有涵蓋位置 k 的區間
void add(int k, llt delta) {
    for (; k <= n; k += k & -k) bit[k] += delta;
}

// 前 k 個數的總和，往前跳過互不重疊的區間
llt sum(int k) {
    llt s = 0;
    for (; k > 0; k -= k & -k) s += bit[k];
    return s;
}

// 區間 [a, b] 的總和等於兩個前綴和相減
llt rangeSum(int a, int b) {
    return sum(b) - sum(a - 1);
}
```

## 線段樹（由下往上，單點修改、區間最小值）
`build(a)` 以索引從 1 開始的陣列 a 建樹，`update(k, u)` 把位置 k 改成 u，`query(a, b)` 回傳區間 [a, b] 的最小值，建樹 O(n)，修改與查詢 O(log n)。
葉節點個數 `sz` 補到不小於 n 的 2 的冪次，位置 k 存在 `tree[sz + k - 1]`，多出的葉節點放 `INT_MAX`。
改成其他運算時，把 `min` 換成該運算，並把 `INT_MAX` 換成不影響答案的值，例如總和用 0、最大值用 `INT_MIN`。
```cpp
int sz;  // 葉節點個數，補到不小於 n 的 2 的冪次
vector<int> tree;  // tree[1] 是根節點，節點 v 的子節點是 2v 與 2v+1

// 以索引從 1 開始的陣列 a 建樹，a[0] 不使用
void build(const vector<int>& a) {
    int n = (int)a.size() - 1;
    sz = 1;
    while (sz < n) sz *= 2;
    tree.assign(2 * sz, INT_MAX);  // 多出的葉節點放 INT_MAX，不影響最小值
    for (int k = 1; k <= n; k++) tree[sz + k - 1] = a[k];
    // 節點編號由大到小計算，子節點一定先算好
    for (int v = sz - 1; v >= 1; v--) tree[v] = min(tree[2 * v], tree[2 * v + 1]);
}

// 位置 k 改成 u，再沿著父節點往上更新
void update(int k, int u) {
    int v = sz + k - 1;
    tree[v] = u;
    for (v /= 2; v >= 1; v /= 2) tree[v] = min(tree[2 * v], tree[2 * v + 1]);
}

// 區間 [a, b] 的最小值
int query(int a, int b) {
    // 換成對應的葉節點編號
    a += sz - 1;
    b += sz - 1;
    int Min = INT_MAX;
    while (a <= b) {
        // a 是右子節點時父節點會超出左邊界，先納入答案再右移
        if (a % 2 == 1) Min = min(Min, tree[a++]);
        // b 是左子節點時父節點會超出右邊界，先納入答案再左移
        if (b % 2 == 0) Min = min(Min, tree[b--]);
        a /= 2;
        b /= 2;
    }
    return Min;
}
```

## 線段樹上二分（第一個不小於 x 的位置）
`build(a)` 以索引從 1 開始的陣列 a 建立區間最大值的線段樹，`update(k, u)` 把位置 k 改成 u，`findFirst(x)` 回傳第一個值不小於 x 的位置，不存在時回傳 0，每次操作 O(log n)。
`findFirst` 從根節點往下走，左子節點的最大值不小於 x 就往左，否則往右，能往左就往左保證停在最左邊的位置。
找第 k 個 1 時改存區間內 1 的個數，左子節點的個數小於 k 時先把 k 減去左子節點的個數再往右。
```cpp
int sz;  // 葉節點個數，補到不小於 n 的 2 的冪次
vector<int> tree;  // 區間最大值，tree[1] 是根節點，位置 k 在葉節點 sz + k - 1

// 以索引從 1 開始的陣列 a 建樹，a[0] 不使用
void build(const vector<int>& a) {
    int n = (int)a.size() - 1;
    sz = 1;
    while (sz < n) sz *= 2;
    tree.assign(2 * sz, INT_MIN);  // 多出的葉節點放 INT_MIN，不會被選到
    for (int k = 1; k <= n; k++) tree[sz + k - 1] = a[k];
    for (int v = sz - 1; v >= 1; v--) tree[v] = max(tree[2 * v], tree[2 * v + 1]);
}

// 位置 k 改成 u，再沿著父節點往上更新
void update(int k, int u) {
    int v = sz + k - 1;
    tree[v] = u;
    for (v /= 2; v >= 1; v /= 2) tree[v] = max(tree[2 * v], tree[2 * v + 1]);
}

// 第一個值不小於 x 的位置，不存在時回傳 0
int findFirst(int x) {
    if (tree[1] < x) return 0;  // 全部的最大值都小於 x
    int v = 1;
    // 左子節點夠大就往左，否則右子節點一定夠大，往右
    while (v < sz) {
        if (tree[2 * v] >= x) v = 2 * v;
        else v = 2 * v + 1;
    }
    return v - sz + 1;
}
```

## 線段樹節點合併（最大子陣列和）
先 `tree.assign(4 * n, Node())` 再呼叫 `build(1, 1, n, a)`，`update(1, 1, n, pos, x)` 把位置 pos 改成 x，`query(1, 1, n, a, b).best` 回傳區間 [a, b] 的最大子陣列和，每次操作 O(log n)。
每個節點記錄總和、最大前綴和、最大後綴和、最大子陣列和，橫跨分界的子陣列是左段的後綴接上右段的前綴。
這裡允許空子陣列，葉節點的前綴、後綴、最大子陣列和至少為 0，`combine` 的左右順序不能對調。
```cpp
// 區間總和、最大前綴和、最大後綴和、最大子陣列和
struct Node {
    llt sum, pre, suf, best;
};

vector<Node> tree;  // 節點 v 的子節點是 2v 與 2v+1，開 4n 個

// 長度為 1 的區間，允許空子陣列，前綴、後綴、最大子陣列和至少為 0
Node makeLeaf(int x) {
    llt v = max(x, 0);
    return {x, v, v, v};
}

// 合併相鄰的左區間 L 與右區間 R
Node combine(const Node& L, const Node& R) {
    Node res;
    res.sum = L.sum + R.sum;
    res.pre = max(L.pre, L.sum + R.pre);  // 只在左區間內，或包含整個左區間再接右區間的前綴
    res.suf = max(R.suf, R.sum + L.suf);  // 只在右區間內，或包含整個右區間再接左區間的後綴
    res.best = max({L.best, R.best, L.suf + R.pre});  // 橫跨分界的是左區間的後綴接右區間的前綴
    return res;
}

// 節點 v 負責 [l, r]，先建好左右子樹再合併
void build(int v, int l, int r, const vector<int>& a) {
    if (l == r) {
        tree[v] = makeLeaf(a[l]);
        return;
    }
    int m = (l + r) / 2;
    build(2 * v, l, m, a);
    build(2 * v + 1, m + 1, r, a);
    tree[v] = combine(tree[2 * v], tree[2 * v + 1]);
}

// 位置 pos 改成 x，返回時重新合併路徑上的節點
void update(int v, int l, int r, int pos, int x) {
    if (l == r) {
        tree[v] = makeLeaf(x);
        return;
    }
    int m = (l + r) / 2;
    if (pos <= m) update(2 * v, l, m, pos, x);
    else update(2 * v + 1, m + 1, r, pos, x);
    tree[v] = combine(tree[2 * v], tree[2 * v + 1]);
}

// 查詢 [a, b]，只落在一側就只往那一側找，橫跨兩側才依左右順序合併
Node query(int v, int l, int r, int a, int b) {
    if (a <= l && r <= b) return tree[v];
    int m = (l + r) / 2;
    if (b <= m) return query(2 * v, l, m, a, b);
    if (a > m) return query(2 * v + 1, m + 1, r, a, b);
    return combine(query(2 * v, l, m, a, b), query(2 * v + 1, m + 1, r, a, b));
}
```

## 懶標記線段樹（區間加值、區間求和）
先 `tree.assign(4 * n, Node())` 再呼叫 `build(1, 1, n, a)`，`update(1, 1, n, a, b, x)` 把區間 [a, b] 每個位置加上 x，`query(1, 1, n, a, b)` 回傳區間總和，每次操作 O(log n)。
完全落在範圍內的節點只更新總和並累加標記，部分重疊時先用 `push` 把標記下推給兩個子節點，再遞迴處理。
需要區間設值時，每個節點再加一個設值標記，套用順序為先設值再加值，做法見 Range Updates and Sums。
```cpp
struct Node {
    llt sum;  // 區間總和
    llt tag;  // 尚未下推的加值，整段每個位置都還要加上 tag
};

vector<Node> tree;  // 節點 v 的子節點是 2v 與 2v+1，開 4n 個

// 對長度 len 的節點 v 整段加上 x
void applyTag(int v, int len, llt x) {
    tree[v].sum += x * len;
    tree[v].tag += x;
}

// 把節點 v 的標記下推給兩個子節點
void push(int v, int l, int r) {
    if (tree[v].tag == 0) return;  // 沒有標記就不必下推
    int m = (l + r) / 2;
    applyTag(2 * v, m - l + 1, tree[v].tag);
    applyTag(2 * v + 1, r - m, tree[v].tag);
    tree[v].tag = 0;
}

// 節點 v 負責 [l, r]，以 a[l..r] 建樹
void build(int v, int l, int r, const vector<int>& a) {
    if (l == r) {
        tree[v].sum = a[l];
        return;
    }
    int m = (l + r) / 2;
    build(2 * v, l, m, a);
    build(2 * v + 1, m + 1, r, a);
    tree[v].sum = tree[2 * v].sum + tree[2 * v + 1].sum;
}

// 區間 [a, b] 每個位置加上 x
void update(int v, int l, int r, int a, int b, llt x) {
    if (b < l || r < a) return;
    // 完全落在範圍內，只更新這個節點並留下標記
    if (a <= l && r <= b) {
        applyTag(v, r - l + 1, x);
        return;
    }
    push(v, l, r);
    int m = (l + r) / 2;
    update(2 * v, l, m, a, b, x);
    update(2 * v + 1, m + 1, r, a, b, x);
    tree[v].sum = tree[2 * v].sum + tree[2 * v + 1].sum;
}

// 區間 [a, b] 的總和
llt query(int v, int l, int r, int a, int b) {
    if (b < l || r < a) return 0;
    if (a <= l && r <= b) return tree[v].sum;
    push(v, l, r);
    int m = (l + r) / 2;
    return query(2 * v, l, m, a, b) + query(2 * v + 1, m + 1, r, a, b);
}
```

## 持久化線段樹（單點修改、區間求和）
各版本的根節點編號存在 `vector<int> root`，`root.push_back(build(1, n, a))` 建立初始版本，`update(root[k], 1, n, pos, x)` 回傳版本 k 的位置 pos 改成 x 之後的新根，`query(root[k], 1, n, a, b)` 回傳版本 k 的區間總和。
每次修改只複製根節點到葉節點路徑上的 O(log n) 個節點，其餘節點與舊版本共用，複製一個版本只需複製它的根節點編號。
節點數約為 2n 加上每次修改的樹高加一，事先 `reserve` 可以避免 `vector` 反覆擴充，遞迴中只保存節點編號，不保存指向 `tree` 元素的參考。
```cpp
struct Node {
    int l, r;  // 左右子節點在 tree 中的編號
    llt sum;  // 區間總和
};

vector<Node> tree;  // 所有版本共用的節點

// 新增一個節點並回傳它的編號
int newNode(int l, int r, llt sum) {
    tree.push_back({l, r, sum});
    return (int)tree.size() - 1;
}

// 以 a[lo..hi] 建立初始版本，回傳根節點編號
int build(int lo, int hi, const vector<int>& a) {
    if (lo == hi) return newNode(0, 0, a[lo]);  // 葉節點用不到子節點編號
    int mid = (lo + hi) / 2;
    int lc = build(lo, mid, a);
    int rc = build(mid + 1, hi, a);
    return newNode(lc, rc, tree[lc].sum + tree[rc].sum);
}

// 在根為 v 的版本上把位置 pos 設成 x，只複製路徑上的節點，回傳新的根
int update(int v, int lo, int hi, int pos, int x) {
    if (lo == hi) return newNode(0, 0, x);
    int mid = (lo + hi) / 2;
    int lc = tree[v].l, rc = tree[v].r;  // 先存成編號，新增節點後舊的參考會失效
    // 只有包含 pos 的那一側換成新節點，另一側沿用舊節點
    if (pos <= mid) lc = update(lc, lo, mid, pos, x);
    else rc = update(rc, mid + 1, hi, pos, x);
    return newNode(lc, rc, tree[lc].sum + tree[rc].sum);
}

// 在根為 v 的版本上計算 [a, b] 的總和
llt query(int v, int lo, int hi, int a, int b) {
    if (b < lo || hi < a) return 0;
    if (a <= lo && hi <= b) return tree[v].sum;
    int mid = (lo + hi) / 2;
    return query(tree[v].l, lo, mid, a, b) + query(tree[v].r, mid + 1, hi, a, b);
}
```
