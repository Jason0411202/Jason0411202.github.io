## 快速冪
`power(a, b)` 回傳 a^b 除以 `MOD` 的餘數，時間複雜度 O(log b)，b 可以大到 10^18，b = 0 時回傳 1，因此 0^0 視為 1。
求 x 的模反元素時呼叫 `power(x, MOD - 2)`，`MOD` 必須是質數，而且 x 不可以是 `MOD` 的倍數。
需要其他模數時把 `MOD` 改成參數傳入，例如 Exponentiation II 的指數要對 `MOD - 1` 取模。
```cpp
const int MOD = 1e9 + 7;

// 快速冪，回傳 a^b 除以 MOD 的餘數
llt power(llt a, llt b) {
    llt result = 1;
    a %= MOD;
    while (b > 0) {
        // b 目前的最低位是 1 時，把目前的 a 乘進答案
        if (b & 1) result = result * a % MOD;
        // a 自乘一次使代表的次方數加倍，b 右移一位
        a = a * a % MOD;
        b >>= 1;
    }
    return result;
}
```

## 階乘、反階乘與二項式係數
先呼叫 `initFact(N)` 預處理 0! 到 N! 與它們的模反元素，之後 `C(n, k)` 以 O(1) 回傳 C(n, k) 除以 `MOD` 的餘數，n 不可超過 N，k 不在 0 到 n 之間時回傳 0。
預處理只對 N! 做一次快速冪，其餘的反階乘由 1/(i-1)! = i/i! 由大到小推出，總時間複雜度 O(N + log MOD)，N 必須小於 `MOD`。
片段內含與快速冪模板相同的 `MOD` 與 `power`，兩個模板一起使用時只需保留一份。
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

## 數論分塊
`sumSigma(n)` 回傳 σ(1) + σ(2) + … + σ(n) 除以 `MOD` 的餘數，σ(i) 是 i 的因數總和，時間複雜度 O(√n)，n = 10^12 時約 2·10^6 段。
總和等於 d 從 1 到 n 的 d × ⌊n/d⌋，⌊n/d⌋ 相同的 d 形成連續區間 [l, r]，其中 q = ⌊n/l⌋、r = ⌊n/q⌋，整段一起計算。
改求其他的 f(d) × ⌊n/d⌋ 總和時，把 `triangle` 換成 f 的前綴和。
```cpp
const int MOD = 1e9 + 7;

// 1 + 2 + … + x 除以 MOD 的餘數
llt triangle(llt x) {
    llt a = x, b = x + 1;
    // x 與 x + 1 恰好一個是偶數，先把偶數除以 2 再各自取模相乘，避免溢位
    if (a % 2 == 0) a /= 2;
    else b /= 2;
    return a % MOD * (b % MOD) % MOD;
}

// 數論分塊，回傳 d 從 1 到 n 的 d × (n / d) 總和除以 MOD 的餘數
llt sumSigma(llt n) {
    llt ans = 0;
    llt l = 1;
    // n / d 相同的 d 形成連續區間 [l, r]，整段一起計算
    while (l <= n) {
        llt q = n / l;
        llt r = n / q;  // 滿足 n / d == q 的最大 d
        // 區間內 d 的總和乘上相同的商 q
        llt sum = (triangle(r) - triangle(l - 1) + MOD) % MOD;
        ans = (ans + q % MOD * sum) % MOD;
        l = r + 1;
    }
    return ans;
}
```

## 質數篩與質因數分解
`sieve(N)` 求出 2 到 N 每個數的最小質因數 `spf` 與 N 以內的質數 `primes`，時間複雜度 O(N log log N)，x ≤ N 是質數若且唯若 `spf[x] == x`。
`factorize(x)` 以最小質因數分解 x ≤ N，每除一次 x 至少減半，時間複雜度 O(log x)。
`factorizeLarge(x)` 以 `primes` 試除分解 x ≤ N^2，例如 N = 10^6 時可分解 10^12 以內的數，最多試除約 7.8·10^4 個質數。
```cpp
vector<int> spf;  // spf[x] 是 x 的最小質因數
vector<int> primes;  // N 以內的質數，由小到大

// 質數篩，求出每個數的最小質因數與所有質數
void sieve(int N) {
    spf.assign(N + 1, 0);
    primes.clear();
    for (int i = 2; i <= N; i++) {
        if (spf[i] != 0) continue;  // 已被更小的質數標記，i 不是質數
        spf[i] = i;
        primes.push_back(i);
        // 比 i^2 小的倍數已被更小的質數標記過
        for (llt j = 1LL * i * i; j <= N; j += i) {
            if (spf[j] == 0) spf[j] = i;
        }
    }
}

// 以最小質因數分解 x，回傳每個質因數與它的次方
vector<pair<int, int>> factorize(int x) {
    vector<pair<int, int>> res;
    while (x > 1) {
        int p = spf[x], e = 0;
        // 把質因數 p 全部除掉並記下次方
        while (x % p == 0) {
            x /= p;
            e++;
        }
        res.push_back({p, e});
    }
    return res;
}

// 以 primes 試除分解 x，primes 必須包含不超過 √x 的所有質數
vector<pair<llt, int>> factorizeLarge(llt x) {
    vector<pair<llt, int>> res;
    for (int p : primes) {
        if (1LL * p * p > x) break;  // 剩下的 x 沒有不超過 √x 的質因數
        if (x % p != 0) continue;
        // 把質因數 p 全部除掉並記下次方
        int e = 0;
        while (x % p == 0) {
            x /= p;
            e++;
        }
        res.push_back({p, e});
    }
    // 剩下的 x 是 1 或一個質數
    if (x > 1) res.push_back({x, 1});
    return res;
}
```

## 莫比烏斯函數與歐拉函數
`mobius(N)` 回傳 μ(0) 到 μ(N)，d 是 t 個相異質數的乘積時 μ(d) = (-1)^t，d 含有平方因數時 μ(d) = 0，μ(1) = 1。
`eulerPhi(N)` 回傳 φ(0) 到 φ(N)，φ(x) 是 1 到 x 之中與 x 互質的數的個數，等於 x 乘上每個相異質因數 p 的 (1 - 1/p)。
兩者都以質數篩的方式處理每個質數的倍數，時間複雜度 O(N log log N)，索引 0 的值沒有意義。
```cpp
// 每個質數 p 讓倍數的 mu 乘上 -1，再把 p^2 的倍數設為 0
vector<int> mobius(int N) {
    vector<int> mu(N + 1, 1);
    vector<bool> composite(N + 1, false);
    for (int p = 2; p <= N; p++) {
        if (composite[p]) continue;
        for (int j = p; j <= N; j += p) {
            if (j > p) composite[j] = true;  // p 本身是質數，其餘倍數是合數
            mu[j] = -mu[j];
        }
        llt sq = 1LL * p * p;  // p^2 可能超過 int
        for (llt j = sq; j <= N; j += sq) mu[j] = 0;
    }
    return mu;
}

// 每個質數 p 讓倍數的 phi 乘上 (1 - 1/p)
vector<int> eulerPhi(int N) {
    vector<int> phi(N + 1);
    iota(phi.begin(), phi.end(), 0);  // 一開始 phi[x] = x
    for (int p = 2; p <= N; p++) {
        if (phi[p] != p) continue;  // phi[p] 已被修改，代表 p 有更小的質因數
        for (int j = p; j <= N; j += p) phi[j] -= phi[j] / p;
    }
    return phi;
}
```

## 矩陣快速冪
`power(A, e)` 回傳方陣 A 的 e 次方，元素除以 `MOD` 取餘數，時間複雜度 O(d^3 log e)，d 是矩陣的邊長。
線性遞迴把相鄰幾項排成狀態向量 v，找出 v_{i+1} = M v_i 的矩陣 M，第 n 組狀態就是 `power(M, n)` 乘上初始向量。
與純量的 `power` 同名但參數型別不同，兩者可以並存，改成 min-plus 乘法時，乘法換成加法、相加換成取最小值，單位矩陣改為對角線 0、其餘無限大。
```cpp
const int MOD = 1e9 + 7;
typedef vector<vector<llt>> Matrix;

// 兩個矩陣相乘，每次相乘再相加後立刻取模
Matrix multiply(const Matrix& A, const Matrix& B) {
    int n = A.size();
    Matrix C(n, vector<llt>(n, 0));
    // 迴圈順序 i、k、j 讓最內層連續存取同一列
    for (int i = 0; i < n; i++) {
        for (int k = 0; k < n; k++) {
            for (int j = 0; j < n; j++) {
                C[i][j] = (C[i][j] + A[i][k] * B[k][j]) % MOD;
            }
        }
    }
    return C;
}

// 矩陣快速冪求 A^e
Matrix power(Matrix A, llt e) {
    int n = A.size();
    // R 從單位矩陣開始，作用相當於數字的 1
    Matrix R(n, vector<llt>(n, 0));
    for (int i = 0; i < n; i++) R[i][i] = 1;
    while (e > 0) {
        if (e & 1) R = multiply(R, A);  // e 的最低位元為 1，把目前的 A 乘進 R
        A = multiply(A, A);  // A 依序變成原本的 1、2、4、8… 次方
        e >>= 1;
    }
    return R;
}
```

## 高斯消去法（模質數）
`gauss(a, m, x)` 解 n 條方程式、m 個未知數的聯立方程式，`a` 是 n 列、m + 1 行的增廣矩陣，最後一行是等號右邊，元素必須介於 0 與 `MOD - 1` 之間。
有解時回傳 `true` 並把一組解存進 `x`，自由變數設為 0，無解時回傳 `false`，時間複雜度 O(nm · min(n, m))。
除以主元改成乘上模反元素，片段內含與快速冪模板相同的 `MOD` 與 `power`，一起使用時只需保留一份。
```cpp
const int MOD = 1e9 + 7;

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

// 解增廣矩陣 a 的聯立方程式，有解時把一組解存進 x 並回傳 true
bool gauss(vector<vector<llt>> a, int m, vector<llt>& x) {
    int n = a.size();
    vector<int> pivot;  // pivot[r] 是第 r 個主元列的主元所在的行
    int row = 0;  // 下一個主元列要放在第 row 列
    for (int col = 0; col < m && row < n; col++) {
        // 在還沒用過的列中找出第 col 行不為 0 的一列
        int sel = -1;
        for (int i = row; i < n; i++) {
            if (a[i][col] != 0) {
                sel = i;
                break;
            }
        }
        if (sel == -1) continue;  // 找不到主元，變數 col 是自由變數
        swap(a[sel], a[row]);
        // 主元列乘上主元的模反元素，讓主元變成 1
        llt inv = power(a[row][col], MOD - 2);
        for (int j = col; j <= m; j++) a[row][j] = a[row][j] * inv % MOD;
        // 下方每一列減去主元列的 a[i][col] 倍，讓主元下方都變成 0
        for (int i = row + 1; i < n; i++) {
            if (a[i][col] == 0) continue;
            llt f = MOD - a[i][col];  // 減去 a[i][col] 倍等同於加上 MOD - a[i][col] 倍
            for (int j = col; j <= m; j++) a[i][j] = (a[i][j] + f * a[row][j]) % MOD;
        }
        pivot.push_back(col);
        row++;
    }
    // 沒有主元的列係數全為 0，等號右邊不為 0 就無解
    for (int i = row; i < n; i++) {
        if (a[i][m] != 0) return false;
    }
    // 自由變數設為 0，由最後一個主元列往上回代
    x.assign(m, 0);
    for (int r = row - 1; r >= 0; r--) {
        int c = pivot[r];
        llt s = a[r][m];
        for (int j = c + 1; j < m; j++) s = (s + (MOD - a[r][j]) * x[j]) % MOD;
        x[c] = s;
    }
    return true;
}
```

## SG 函數與 mex
`mex(s)` 回傳 s 中沒有出現的最小非負整數，k 個數最多佔據 0 到 k 之中的 k 個值，因此答案不超過 k，只需標記 0 到 k。
`subtractionGrundy(N, moves)` 回傳減法遊戲的 SG 值 `g[0]` 到 `g[N]`，每一步可以從堆中取走 `moves` 中的任一數量，時間複雜度 O(N · k)，k 是 `moves` 的大小。
多堆組成的遊戲依 Sprague-Grundy 定理把各堆的 SG 值做 XOR，結果不為 0 時先手必勝，為 0 時後手必勝。
```cpp
// 回傳 s 中沒有出現的最小非負整數
int mex(const vector<int>& s) {
    int k = s.size();
    // 答案一定不超過 k，只需標記 0 到 k
    vector<bool> seen(k + 1, false);
    for (int v : s) {
        if (v <= k) seen[v] = true;
    }
    int res = 0;
    while (seen[res]) res++;
    return res;
}

// 減法遊戲的 SG 值，每一步從堆中取走 moves 中的任一數量
vector<int> subtractionGrundy(int N, const vector<int>& moves) {
    vector<int> g(N + 1, 0);  // g[0] = 0 代表無法行動的狀態
    for (int x = 1; x <= N; x++) {
        // 收集走一步可以到達的狀態的 SG 值，再取 mex
        vector<int> nxt;
        for (int t : moves) {
            if (t <= x) nxt.push_back(g[x - t]);
        }
        g[x] = mex(nxt);
    }
    return g;
}
```
