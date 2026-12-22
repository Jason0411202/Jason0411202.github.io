## 單調佇列：視窗最小值
`slidingMin(a, k)` 回傳每個長度為 k 的視窗最小值，共 n-k+1 項，時間複雜度 O(n)。
`deque` 存索引，對應的值由前往後嚴格遞增，最前端就是視窗最小值，並以索引判斷元素是否已離開視窗。
求最大值時，把彈出條件改成 `a[dq.back()] <= a[i]`。
```cpp
// 回傳每個長度為 k 的視窗最小值，第 s 項對應 a[s] 到 a[s + k - 1]
vector<int> slidingMin(const vector<int>& a, int k) {
    int n = a.size();
    deque<int> dq;  // 存索引，對應的值由前往後嚴格遞增
    vector<int> res;
    for (int i = 0; i < n; i++) {
        // 不小於 a[i] 的舊元素不可能再成為最小值，從後端彈出
        while (!dq.empty() && a[dq.back()] >= a[i]) dq.pop_back();
        dq.push_back(i);
        // 最前端的索引離開視窗就移除，每一步最多一個
        if (dq.front() <= i - k) dq.pop_front();
        // 視窗滿 k 個元素後，最前端就是最小值
        if (i >= k - 1) res.push_back(a[dq.front()]);
    }
    return res;
}
```

## 分塊前後綴：視窗 OR
`slidingOr(a, k)` 回傳每個長度為 k 的視窗 OR，時間與額外空間都是 O(n)。
把 `|` 換成 `&`、`min`、`max` 或 `__gcd`，即可處理其他滿足結合律、而且重複計算不影響結果的運算。
總和、XOR 這類重複計算會改變結果的運算，視窗恰好是一整塊時只能取 `pre[i]`。
```cpp
// 回傳每個長度為 k 的視窗 OR，視窗由左塊的後綴與右塊的前綴組成
vector<int> slidingOr(const vector<int>& a, int k) {
    int n = a.size();
    // 每 k 個元素切成一塊，pre[i] 是塊頭到 i 的 OR，suf[i] 是 i 到塊尾的 OR
    vector<int> pre(n), suf(n);
    for (int s = 0; s < n; s += k) {
        int e = min(s + k, n) - 1;  // 這一塊是 a[s] 到 a[e]，最後一塊可能不足 k 個
        pre[s] = a[s];
        for (int i = s + 1; i <= e; i++) pre[i] = pre[i - 1] | a[i];
        suf[e] = a[e];
        for (int i = e - 1; i >= s; i--) suf[i] = suf[i + 1] | a[i];
    }
    // 視窗 [i - k + 1, i] 的 OR
    vector<int> res;
    for (int i = k - 1; i < n; i++) res.push_back(suf[i - k + 1] | pre[i]);
    return res;
}
```

## 座標壓縮
`compress(a)` 把 a 的每個值換成 0 到 m-1 的排名，m 是不同值的個數，時間複雜度 O(n log n)。
回傳的 `vals[r]` 是排名 r 對應的原值，大小與相等關係都保持不變，壓縮後即可用長度 m 的 `vector` 計數。
BIT 需要從 1 開始的索引時，改用排名加 1。
```cpp
// 把 a 的每個值換成它在排序去重後的位置，回傳排序去重後的所有值
vector<int> compress(vector<int>& a) {
    vector<int> vals = a;
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    // lower_bound 回傳第一個不小於目標的位置，減去 begin 得到從 0 開始的排名
    for (int& x : a) x = lower_bound(vals.begin(), vals.end(), x) - vals.begin();
    return vals;
}
```

## 延遲刪除的 priority_queue：視窗眾數
`slidingMode(a, k, m)` 回傳每個長度為 k 的視窗眾數，次數相同時取最小值，時間複雜度 O(n log n)。
a 的值須先以座標壓縮換成 0 到 m-1，回傳的是壓縮後的值，再以 `vals` 換回原值。
紀錄 `{c, -v}` 只在 `counter[v]` 仍等於 c 時有效，查詢前先丟掉堆頂的過期紀錄，這種做法稱為延遲刪除。
```cpp
// 回傳每個長度為 k 的視窗眾數，a 的值須先壓縮成 0 到 m-1，次數相同時取較小的值
vector<int> slidingMode(const vector<int>& a, int k, int m) {
    int n = a.size();
    vector<int> counter(m, 0);  // counter[v] 是 v 在視窗內出現的次數
    // 紀錄 {counter[v], -v}，最大者是次數最多、次數相同時值最小的紀錄
    priority_queue<pair<int, int>> pq;
    vector<int> res;
    for (int i = 0; i < n; i++) {
        // 次數改變就放入一筆新紀錄，舊紀錄留著不處理
        counter[a[i]]++;
        pq.push({counter[a[i]], -a[i]});
        if (i >= k) {
            int y = a[i - k];
            counter[y]--;
            if (counter[y] > 0) pq.push({counter[y], -y});  // 次數歸零就不放入
        }
        if (i >= k - 1) {
            // 丟掉次數與目前不符的過期紀錄，堆頂的有效紀錄就是眾數
            while (pq.top().first != counter[-pq.top().second]) pq.pop();
            res.push_back(-pq.top().second);
        }
    }
    return res;
}
```

## 視窗 mex
`slidingMex(a, k)` 回傳每個長度為 k 的視窗 mex，也就是沒有出現在視窗內的最小非負整數，時間複雜度 O(n log k)。
a 的值須為非負整數，視窗只有 k 個元素，mex 不超過 k，因此不小於 k 的值直接略過，不需要座標壓縮。
```cpp
// 回傳每個長度為 k 的視窗 mex
vector<int> slidingMex(const vector<int>& a, int k) {
    int n = a.size();
    // mex 不超過 k，只需記錄 0 到 k-1 的出現次數
    vector<int> counter(k, 0);
    // missing 存放 0 到 k 之中沒有出現在視窗內的數，k 永遠留在裡面
    set<int> missing;
    for (int v = 0; v <= k; v++) missing.insert(v);
    vector<int> res;
    for (int i = 0; i < n; i++) {
        // 加入 a[i]，次數從 0 變成 1 時從 missing 刪除
        if (a[i] < k) {
            if (counter[a[i]] == 0) missing.erase(a[i]);
            counter[a[i]]++;
        }
        // 移除 a[i - k]，次數從 1 變成 0 時放回 missing
        if (i >= k && a[i - k] < k) {
            int v = a[i - k];
            counter[v]--;
            if (counter[v] == 0) missing.insert(v);
        }
        // missing 的最小值就是 mex
        if (i >= k - 1) res.push_back(*missing.begin());
    }
    return res;
}
```

## 兩個 multiset：中位數與成本
`MedianSet` 維護一組可重複的整數，`insert`、`erase` 都是 O(log n)，`median()` 回傳第 (size+1)/2 小的元素，`cost()` 回傳全部改成中位數的最小總成本。
滑動視窗中每一步先 `insert(x[i])`，i ≥ k 時再 `erase(x[i - k])`，視窗滿 k 個元素後查詢。
`erase` 的值必須在集合中，`median()` 與 `cost()` 只能在集合不為空時呼叫。
```cpp
// low 存較小的一半，high 存較大的一半，low 的元素都不大於 high 的元素
struct MedianSet {
    multiset<int> low, high;
    llt sumLow = 0, sumHigh = 0;  // 兩邊的元素總和，用來計算成本
    // 調整個數，使 low 比 high 多 0 或 1 個元素，搬移時同步更新總和
    void balance() {
        while (low.size() > high.size() + 1) {
            int v = *low.rbegin();
            low.erase(prev(low.end()));
            high.insert(v);
            sumLow -= v;
            sumHigh += v;
        }
        while (low.size() < high.size()) {
            int v = *high.begin();
            high.erase(high.begin());
            low.insert(v);
            sumHigh -= v;
            sumLow += v;
        }
    }
    // 不大於 low 的最大值就放進 low，否則放進 high
    void insert(int x) {
        if (low.empty() || x <= *low.rbegin()) {
            low.insert(x);
            sumLow += x;
        } else {
            high.insert(x);
            sumHigh += x;
        }
        balance();
    }
    // 刪除一個 x，用 find 只刪除一個相同的值
    void erase(int x) {
        if (x <= *low.rbegin()) {
            low.erase(low.find(x));
            sumLow -= x;
        } else {
            high.erase(high.find(x));
            sumHigh -= x;
        }
        balance();
    }
    // 第 (size + 1) / 2 小的元素，個數為偶數時是較小的中位數
    int median() {
        return *low.rbegin();
    }
    // low 的元素都增加到中位數，high 的元素都減少到中位數
    llt cost() {
        llt med = median();
        return med * (llt)low.size() - sumLow + sumHigh - med * (llt)high.size();
    }
};
```

## BIT：視窗逆序對
`BIT` 支援單點加值與前綴和查詢，兩者都是 O(log m)，索引從 1 到 m。
`slidingInversions(a, k, m)` 回傳每個長度為 k 的視窗逆序對個數，a 的值須先以座標壓縮換成 1 到 m，時間複雜度 O(n log m)。
離開的元素扣掉剩餘元素中比它小的個數，加入的元素加上原有元素中比它大的個數。
```cpp
// BIT，bit[v] 是 v - lowbit(v) + 1 到 v 的出現次數總和，索引從 1 到 m
struct BIT {
    int m;
    vector<int> bit;
    BIT(int size) : m(size), bit(size + 1, 0) {}
    // 數值 v 的出現次數加上 delta
    void add(int v, int delta) {
        for (; v <= m; v += v & -v) bit[v] += delta;
    }
    // 回傳數值不大於 v 的元素個數
    int query(int v) {
        int sum = 0;
        for (; v > 0; v -= v & -v) sum += bit[v];
        return sum;
    }
};

// 回傳每個長度為 k 的視窗逆序對個數，a 的值須先壓縮成 1 到 m
vector<llt> slidingInversions(const vector<int>& a, int k, int m) {
    int n = a.size();
    BIT t(m);
    llt inv = 0;  // 逆序對最多約 k^2 / 2，超過 int
    vector<llt> res;
    for (int i = 0; i < n; i++) {
        // 刪除最左邊的元素，扣掉它與右邊比它小的元素形成的逆序對
        if (i >= k) {
            t.add(a[i - k], -1);
            inv -= t.query(a[i - k] - 1);
        }
        // 加入新元素，加上它與左邊比它大的元素形成的逆序對
        int before = min(i, k - 1);  // 加入前視窗內的元素個數
        inv += before - t.query(a[i]);
        t.add(a[i], 1);
        if (i >= k - 1) res.push_back(inv);
    }
    return res;
}
```

## 李超線段樹
`LiChao lc(m, init)` 建立定義域為整數 0 到 m-1 的李超線段樹，每個節點一開始保存水平線 y = init，init 取答案的下限，例如 0 或 `LLONG_MIN / 4`。
`lc.add(a, b)` 加入直線 y = a·x + b，`lc.get(x)` 回傳所有直線在 x 的最大值，兩者都是 O(log m)。
求最小值時，把斜率與截距都取負號後加入，查詢結果再取負號。
```cpp
// 李超線段樹，查詢整數點 x 上所有直線 y = a·x + b 的最大值
struct LiChao {
    int m;
    vector<llt> a, b;  // 每個節點保存的直線斜率與截距
    // 每個節點一開始保存水平線 y = init
    LiChao(int size, llt init) : m(size), a(4 * size, 0), b(4 * size, init) {}
    // 把直線 y = na·x + nb 加入節點 id 負責的區間 [lo, hi]
    void insert(int id, int lo, int hi, llt na, llt nb) {
        int mid = (lo + hi) / 2;
        bool leftBetter = na * lo + nb > a[id] * lo + b[id];
        bool midBetter = na * mid + nb > a[id] * mid + b[id];
        // 中點較大的直線留在節點
        if (midBetter) {
            swap(a[id], na);
            swap(b[id], nb);
        }
        if (lo == hi) return;
        // 左端點與中點的勝負不同代表交點在左半邊，較小的直線往那一側遞迴
        if (leftBetter != midBetter) insert(id * 2, lo, mid, na, nb);
        else insert(id * 2 + 1, mid + 1, hi, na, nb);
    }
    // 取根到葉子 x 路徑上所有直線在 x 的最大值
    llt query(int id, int lo, int hi, int x) {
        llt res = a[id] * x + b[id];
        if (lo == hi) return res;
        int mid = (lo + hi) / 2;
        if (x <= mid) return max(res, query(id * 2, lo, mid, x));
        return max(res, query(id * 2 + 1, mid + 1, hi, x));
    }
    // 加入直線 y = na·x + nb
    void add(llt na, llt nb) {
        insert(1, 0, m - 1, na, nb);
    }
    // 回傳所有直線在 x 的最大值
    llt get(int x) {
        return query(1, 0, m - 1, x);
    }
};
```
