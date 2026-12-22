## 逐位元計數
`countBit(n, b)` 回傳 0 到 n 之中第 b 個位元為 1 的整數個數，`countOnes(n)` 回傳 0 到 n 所有整數的二進位表示中 1 的總個數，時間複雜度 O(log n)。
第 b 個位元以 2^(b+1) 個數為週期，先連續 2^b 個 0 再連續 2^b 個 1，完整週期各有 2^b 個 1，最後不完整的週期只有超過前 2^b 個的部分是 1。
區間 [l, r] 的答案是 `countOnes(r) - countOnes(l - 1)`，n ≤ 10^17 時總數不會超過 `llt` 的範圍。
```cpp
// 0 到 n 之中第 b 個位元為 1 的整數個數
llt countBit(llt n, int b) {
    llt half = 1LL << b;  // 每個週期先 half 個 0，再 half 個 1
    llt period = 2 * half;
    llt full = (n + 1) / period;  // 0 到 n 共 n+1 個數，完整週期的個數
    llt rest = (n + 1) % period;  // 最後不完整週期的長度
    llt res = full * half;
    if (rest > half) res += rest - half;  // 不完整的週期只有超過前 half 個的部分是 1
    return res;
}

// 0 到 n 所有整數的二進位表示中 1 的總個數，只需考慮 2^b ≤ n 的位元
llt countOnes(llt n) {
    llt res = 0;
    for (int b = 0; (1LL << b) <= n; b++) res += countBit(n, b);
    return res;
}
```

## 二進位 Trie（最大 XOR）
把數字由最高位元到最低位元存進 Trie，`queryMax(x)` 回傳 x 與已插入的數做 XOR 的最大值，插入與查詢都是 O(B)。
`B` 是位元數，數值小於 2^30 時取 30，插入 m 個數之前先以 `trie.assign(B * m + 1, array<int, 2>())` 配置節點並把 `nodes` 設為 1，查詢前至少要插入一個數。
求子陣列的最大 XOR 時先插入前綴 0，再對每個前綴 XOR 先查詢、後插入。
```cpp
const int B = 30;  // 數值小於 2^30

vector<array<int, 2>> trie;  // trie[v][c] 是節點 v 往位元 c 走的子節點編號，0 代表不存在
int nodes = 1;  // 已使用的節點數，根節點的編號是 0

// 把 x 由最高位元到最低位元插入 Trie，子節點不存在就新增
void insertNum(int x) {
    int v = 0;
    for (int b = B - 1; b >= 0; b--) {
        int c = (x >> b) & 1;
        if (trie[v][c] == 0) trie[v][c] = nodes++;
        v = trie[v][c];
    }
}

// 回傳 x 與 Trie 中的數做 XOR 的最大值
int queryMax(int x) {
    int v = 0, res = 0;
    for (int b = B - 1; b >= 0; b--) {
        int c = (x >> b) & 1;
        // 優先走與 x 的第 b 個位元相反的子節點，讓結果的第 b 個位元為 1
        if (trie[v][c ^ 1] != 0) {
            res |= 1 << b;
            v = trie[v][c ^ 1];
        } else {
            v = trie[v][c];
        }
    }
    return res;
}
```

## 線性基
`insertBasis(basis, x)` 把 x 加入線性基，x 能由現有的基底 XOR 得到時不加入並回傳 `false`，時間複雜度 O(B)，B 是 `basis` 的長度。
以 `vector<int> basis(30, 0)` 宣告，`basis[b]` 是最高位元為 b 的基底，0 代表不存在，r 個基底恰好能湊出 2^r 種相異的子集合 XOR 值。
`maxXor(basis)` 由高位往低位貪心，回傳子集合 XOR 的最大值，數值到 10^18 時把 `int` 改成 `llt` 並使用 60 個位元。
```cpp
// 把 x 加入線性基，x 能由現有的基底 XOR 得到時回傳 false
bool insertBasis(vector<int>& basis, int x) {
    // 由高位往低位消去 x 的位元，遇到空位就放進線性基
    for (int b = (int)basis.size() - 1; b >= 0; b--) {
        if (((x >> b) & 1) == 0) continue;
        if (basis[b] == 0) {
            basis[b] = x;
            return true;
        }
        x ^= basis[b];  // 消去第 b 個位元，能得到的值不變
    }
    return false;  // x 被消成 0
}

// 子集合 XOR 的最大值，由高位往低位貪心，XOR 後變大就選這個基底
int maxXor(const vector<int>& basis) {
    int res = 0;
    for (int b = (int)basis.size() - 1; b >= 0; b--) {
        res = max(res, res ^ basis[b]);
    }
    return res;
}
```

## 線性基最簡形式
`reduceBasis(basis)` 把線性基化成最簡形式，回傳依最高位元由小到大排列的基底 `v`，每個基底的最高位元在其他基底中都是 0，時間複雜度 O(B^2)。
`kthXor(v, j)` 回傳由小到大第 j 個相異的子集合 XOR 值，j 從 0 起算且小於 2^r，j 的第 i 個位元為 1 代表選取 `v[i]`。
n 個數、r 個基底時，每個相異值恰好由 2^(n-r) 個子集合得到。
```cpp
// 化成最簡形式，回傳依最高位元由小到大排列的基底
vector<int> reduceBasis(vector<int> basis) {
    int L = basis.size();
    // 由低位往高位處理，讓每個基底的最高位元只在該基底中為 1
    for (int b = 0; b < L; b++) {
        if (basis[b] == 0) continue;
        for (int c = b + 1; c < L; c++) {
            if ((basis[c] >> b) & 1) basis[c] ^= basis[b];
        }
    }
    vector<int> v;
    for (int b = 0; b < L; b++) {
        if (basis[b] != 0) v.push_back(basis[b]);
    }
    return v;
}

// 由小到大第 j 個相異的子集合 XOR 值，j 的第 i 個位元為 1 代表選取 v[i]
int kthXor(const vector<int>& v, int j) {
    int res = 0;
    for (int i = 0; i < (int)v.size(); i++) {
        if ((j >> i) & 1) res ^= v[i];
    }
    return res;
}
```

## XOR 金字塔往上 d 層
`pyramidUp(a, d)` 回傳底層 `a` 往上 d 層後的那一列，長度為 n-d，時間複雜度 O(n log d)。
令 s = 2^t，往上 s 層後的第 j 個數是 `a[j]` 與 `a[j + s]` 的 XOR，因此把 d 拆成二進位逐段往上，d = n-1 時剩下的唯一一個數就是頂端。
只求頂端時可以改用二項式係數的奇偶，滿足 `(k & (n - 1)) == k` 的位置 k 恰好是要 XOR 進答案的數。
```cpp
// 回傳底層 a 往上 d 層後的那一列，長度為 n-d
vector<int> pyramidUp(vector<int> a, int d) {
    int len = a.size();  // 目前這一列的長度
    // 由低位往高位檢查 d 的每個位元，第 t 個位元為 1 就往上 2^t 層
    for (int t = 0; (1 << t) <= d; t++) {
        if (((d >> t) & 1) == 0) continue;
        int s = 1 << t;
        // 往上 2^t 層後，第 j 個數是原本第 j 個與第 j + s 個數的 XOR
        for (int j = 0; j + s < len; j++) a[j] ^= a[j + s];  // a[j + s] 尚未更新，仍是上一段的值
        len -= s;
    }
    a.resize(len);
    return a;
}
```

## SOS DP
`sosSubset(f, B)` 執行後 `f[mask]` 是 mask 所有子遮罩上原本數值的總和，`sosSuperset(f, B)` 則是所有超遮罩上的總和，`f` 的長度為 2^B，時間複雜度 O(B · 2^B)。
每一輪只處理一個位元，同一輪讀取的格子不會在這一輪被修改，因此可以原地更新。
把 `+=` 換成 `^=` 或取最大值，即可對子遮罩求 XOR 或最大值。
```cpp
// 子遮罩和，執行後 f[mask] 是 mask 所有子遮罩上原本數值的總和
void sosSubset(vector<llt>& f, int B) {
    for (int b = 0; b < B; b++) {
        for (int mask = 0; mask < (1 << B); mask++) {
            // 第 b 個位元為 1 的遮罩，併入該位元為 0 的那一半子遮罩
            if (mask & (1 << b)) f[mask] += f[mask ^ (1 << b)];
        }
    }
}

// 超遮罩和，執行後 f[mask] 是 mask 所有超遮罩上原本數值的總和
void sosSuperset(vector<llt>& f, int B) {
    for (int b = 0; b < B; b++) {
        for (int mask = 0; mask < (1 << B); mask++) {
            // 第 b 個位元為 0 的遮罩，併入該位元為 1 的那一半超遮罩
            if ((mask & (1 << b)) == 0) f[mask] += f[mask | (1 << b)];
        }
    }
}
```

## SOS DP 的逆運算
`sosSupersetInverse(g, B)` 是 `sosSuperset` 的逆運算，`g[mask]` 原本是 mask 所有超遮罩上的總和，執行後還原成 mask 自己的值並對 `MOD` 取模，時間複雜度 O(B · 2^B)。
典型用法是先算出 AND 為 mask 超遮罩的方法數，再逆運算得到 AND 恰好等於 mask 的方法數，這個過程等同於排容原理。
`g` 的值需先介於 0 到 MOD-1 之間，子遮罩方向的逆運算改成對第 b 個位元為 1 的遮罩減去 `g[mask ^ (1 << b)]`。
```cpp
const int MOD = 1e9 + 7;

// 超遮罩和的逆運算，執行後 g[mask] 是 mask 自己的值，對 MOD 取模
void sosSupersetInverse(vector<llt>& g, int B) {
    for (int b = 0; b < B; b++) {
        for (int mask = 0; mask < (1 << B); mask++) {
            // 第 b 個位元為 0 的遮罩，扣掉該位元為 1 的那一半超遮罩，相減後加回 MOD 避免負數
            if ((mask & (1 << b)) == 0) g[mask] = (g[mask] - g[mask | (1 << b)] + MOD) % MOD;
        }
    }
}
```

## FWHT（XOR 卷積）
`xorConvolution(a, b)` 回傳陣列 `c`，`c[k]` 是所有滿足 i XOR j = k 的 `a[i] * b[j]` 的總和，`a` 與 `b` 的長度必須是相同的 2 的冪次 N，時間複雜度 O(N log N)。
`fwht(f)` 原地做一次轉換，轉換兩次會得到原陣列的 N 倍，因此逆轉換是再轉換一次後除以 N。
中間值可能超過 `llt` 時改為取模，除以 N 改成乘上 N 的模反元素。
```cpp
// FWHT，逐一處理每個位元，把只差在該位元的兩格 u、w 換成 u + w 與 u - w
void fwht(vector<llt>& f) {
    int n = f.size();
    for (int len = 1; len < n; len *= 2) {
        for (int i = 0; i < n; i += 2 * len) {
            for (int j = i; j < i + len; j++) {
                llt u = f[j], w = f[j + len];
                f[j] = u + w;
                f[j + len] = u - w;
            }
        }
    }
}

// XOR 卷積，c[k] 是所有滿足 i XOR j = k 的 a[i] * b[j] 的總和
vector<llt> xorConvolution(vector<llt> a, vector<llt> b) {
    int n = a.size();
    // 轉換後逐項相乘，再轉換一次並除以 n
    fwht(a);
    fwht(b);
    for (int i = 0; i < n; i++) a[i] *= b[i];
    fwht(a);
    for (int i = 0; i < n; i++) a[i] /= n;
    return a;
}
```
