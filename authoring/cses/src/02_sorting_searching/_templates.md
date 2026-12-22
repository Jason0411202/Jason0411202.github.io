## 座標壓縮
把每個數值換成它在所有相異值中由小到大的名次，大小與相等關係不變，範圍縮小到 0 到 m-1，之後可用 `vector` 取代 `map`，時間複雜度 O(n log n)。
呼叫 `compress(a)` 後 `a` 的每個值都換成名次，回傳的 `vals` 是排序去重後的原值，`vals[a[i]]` 可以取回原值。搭配 BIT 這類位置從 1 開始的結構時，名次要再加一。
```cpp
// 把 a 的每個值換成它在 vals 中的索引，回傳排序去重後的 vals
vector<int> compress(vector<int>& a) {
    vector<int> vals = a;
    sort(vals.begin(), vals.end());
    // unique 只移除相鄰的重複元素，因此先排序
    vals.erase(unique(vals.begin(), vals.end()), vals.end());
    for (int i = 0; i < (int)a.size(); i++) a[i] = lower_bound(vals.begin(), vals.end(), a[i]) - vals.begin();
    return vals;
}
```

## multiset 取出不超過 x 的最大值
在會變動的集合中找出不超過 x 的最大元素並刪除，每次 O(log n)，用於 Concert Tickets 的買票與 Movie Festival II 的指派成員。
元素需為非負整數，回傳 -1 代表所有元素都大於 x。
```cpp
// 取出 s 中不超過 x 的最大值並刪除，不存在時回傳 -1
int takeAtMost(multiset<int>& s, int x) {
    auto it = s.upper_bound(x);  // 第一個大於 x 的元素
    if (it == s.begin()) return -1;  // 所有元素都大於 x
    it--;
    int v = *it;
    s.erase(it);  // 傳入迭代器只刪除這一個，傳入數值會刪除所有相同的值
    return v;
}
```

## 對答案二分搜
答案的可行性具有單調性時，以 O(log(hi - lo)) 次判定找出最小的可行值，用於 Factory Machines 與 Array Division。
使用前自行實作 `check` 並選好初始值，`lo` 必須不可行、`hi` 必須可行。要找最大的可行值時把條件反過來，維持 `lo` 可行、`hi` 不可行。
```cpp
// x 可行時回傳 true，需滿足 x 可行則所有大於 x 的值也可行
bool check(llt x);

// lo 不可行、hi 可行，回傳最小的可行值
llt searchAnswer(llt lo, llt hi) {
    while (hi - lo > 1) {
        llt mid = lo + (hi - lo) / 2;  // 寫成這樣可避免 lo + hi 溢位
        if (check(mid)) hi = mid;
        else lo = mid;
    }
    return hi;
}
```

## 滑動視窗
以相異值不超過 k 種的子陣列個數為例，對每個右端點找出最小的合法左端點，時間複雜度 O(n log n)，用於 Distinct Values Subarrays II。
改寫加入、移出與合法條件即可套用到其他題目，例如 Playlist 改成取 r - l + 1 的最大值，Subarray Sums I 改成維護視窗總和。
```cpp
// 相異值不超過 k 種的子陣列個數
llt countAtMostK(const vector<int>& x, int k) {
    map<int, int> counter;  // 視窗 x[l..r] 內每個值出現的次數
    llt ans = 0;
    int l = 0;
    for (int r = 0; r < (int)x.size(); r++) {
        counter[x[r]]++;
        // 相異值超過 k 種就從左邊移出，次數歸零的值要從 map 刪除
        while ((int)counter.size() > k) {
            counter[x[l]]--;
            if (counter[x[l]] == 0) counter.erase(x[l]);
            l++;
        }
        // 左端點在 l 到 r 之間的子陣列都合法
        ans += r - l + 1;
    }
    return ans;
}
```

## 前綴和搭配 map 計數子陣列
計算總和恰好為 x 的子陣列個數，元素可以是負數，時間複雜度 O(n log n)，用於 Subarray Sums II。
判斷整除時改存前綴和除以 n 的餘數，負的餘數要調整到 0 到 n-1，並改用長度為 n 的 `vector` 計數，如 Subarray Divisibility。
```cpp
// 總和恰好為 x 的子陣列個數
llt countSumX(const vector<int>& a, llt x) {
    map<llt, int> counter;  // counter[s] 是目前為止前綴和等於 s 的個數
    counter[0] = 1;  // 空前綴的和為 0
    llt prefix = 0, ans = 0;
    for (int i = 0; i < (int)a.size(); i++) {
        prefix += a[i];
        // 之前前綴和為 prefix - x 的位置都能當左端點，用 find 查詢以免插入新鍵
        auto it = counter.find(prefix - x);
        if (it != counter.end()) ans += it->second;
        counter[prefix]++;  // 先查詢再加入，x = 0 時才不會配到自己
    }
    return ans;
}
```

## 單調堆疊
對每個位置找出左邊最近、值嚴格較小的位置，每個位置最多推入與彈出各一次，時間複雜度 O(n)，用於 Nearest Smaller Values。
回傳的位置從 0 開始，不存在時為 -1。找右邊最近的位置時改成由右往左掃描，允許相等時把 `>=` 改成 `>`。
```cpp
// res[i] 是 i 左邊最近、值比 x[i] 小的位置，不存在時為 -1
vector<int> nearestSmaller(const vector<int>& x) {
    int n = x.size();
    vector<int> res(n);
    stack<int> st;  // 存位置，由底到頂對應的值嚴格遞增
    for (int i = 0; i < n; i++) {
        // 值大於等於 x[i] 的位置之後不可能再成為答案
        while (!st.empty() && x[st.top()] >= x[i]) st.pop();
        if (st.empty()) res[i] = -1;
        else res[i] = st.top();
        st.push(i);
    }
    return res;
}
```

## 單調佇列
求每個位置結尾、寬度 k 的視窗最小值，開頭不足 k 個時取已有的部分，時間複雜度 O(n)。
Maximum Subarray Sum II 對前綴和取寬度 b - a + 1 的視窗最小值，右端點 r 的最佳總和是 `prefix[r] - res[r - a]`。求最大值時把 `>=` 改成 `<=`。
```cpp
// res[i] 是 a[max(0, i-k+1)..i] 的最小值
vector<llt> windowMin(const vector<llt>& a, int k) {
    int n = a.size();
    vector<llt> res(n);
    deque<int> dq;  // 存位置，由前到後對應的值嚴格遞增
    for (int i = 0; i < n; i++) {
        // 尾端不比 a[i] 小的候選會比 i 更早離開視窗，之後不可能是最小值
        while (!dq.empty() && a[dq.back()] >= a[i]) dq.pop_back();
        dq.push_back(i);
        // 前端已離開視窗就移除
        while (dq.front() <= i - k) dq.pop_front();
        res[i] = a[dq.front()];
    }
    return res;
}
```

## BIT
BIT 又稱樹狀數組，支援單點加值與前綴總和查詢，兩者都是 O(log n)，用於 Nested Ranges Count。
位置必須從 1 開始，`i` 為 0 時 `i & -i` 也是 0，`add` 會陷入無窮迴圈。區間 [l, r] 的總和為 `query(r) - query(l - 1)`。
```cpp
struct BIT {
    int n;
    vector<llt> bit;  // bit[i] 是位置 i - lowbit(i) + 1 到 i 的總和
    BIT(int n) : n(n), bit(n + 1, 0) {}
    // 位置 i 加上 v
    void add(int i, llt v) {
        for (; i <= n; i += i & -i) bit[i] += v;
    }
    // 位置 1 到 i 的總和
    llt query(int i) {
        llt sum = 0;
        for (; i > 0; i -= i & -i) sum += bit[i];
        return sum;
    }
};
```

## 線段樹找第 k 名
維護一組可刪除的位置 0 到 n-1，找出目前第 k 小的位置與刪除位置都是 O(log n)，可取代 pbds 的 `find_by_order` 處理 Josephus Problem II。
名次 k 從 0 開始，呼叫 `kth` 前需保證 k 小於目前的元素個數。
以陣列實作，常數比 pbds 小，也不依賴 GCC 的擴充函式庫。
```cpp
// seg[v] 是節點 v 負責的位置中還存在的個數，節點 v 的左右子節點是 2v 與 2v+1
struct KthTree {
    int sz;
    vector<int> seg;
    // 位置 0 到 n-1 一開始都存在，葉子數補到 2 的冪次
    KthTree(int n) {
        sz = 1;
        while (sz < n) sz *= 2;
        seg.assign(2 * sz, 0);
        for (int i = 0; i < n; i++) seg[sz + i] = 1;
        for (int v = sz - 1; v >= 1; v--) seg[v] = seg[2 * v] + seg[2 * v + 1];
    }
    // 從根往下找第 k 名，k 是目標在目前子樹中的名次
    int kth(int k) {
        int v = 1;
        while (v < sz) {
            if (seg[2 * v] > k) {
                v = 2 * v;
            } else {
                k -= seg[2 * v];  // 跳過左半邊的元素
                v = 2 * v + 1;
            }
        }
        return v - sz;
    }
    // 刪除位置 i，從葉子往上把經過的節點個數減一
    void erase(int i) {
        for (int v = sz + i; v >= 1; v /= 2) seg[v]--;
    }
};
```
